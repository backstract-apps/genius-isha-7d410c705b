from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_crm_contact_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.CrmContactNotes)

    crm_contact_notes_all = query.all()
    crm_contact_notes_all = (
        [new_data.to_dict() for new_data in crm_contact_notes_all]
        if crm_contact_notes_all
        else crm_contact_notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_contact_notes_all": crm_contact_notes_all},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    agent_id: Union[int, float] = raw_data.agent_id
    workspace_id: Union[int, float] = raw_data.workspace_id
    session_token: str = raw_data.session_token
    visitor_identifier: str = raw_data.visitor_identifier
    message_role: str = raw_data.message_role
    message_content: str = raw_data.message_content
    response_content: str = raw_data.response_content
    cited_chunk_ids: str = raw_data.cited_chunk_ids
    token_usage: Union[int, float] = raw_data.token_usage
    response_time_ms: Union[int, float] = raw_data.response_time_ms
    is_from_lead_capture: Union[int, float] = raw_data.is_from_lead_capture
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "agent_id": agent_id,
        "token_usage": token_usage,
        "message_role": message_role,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "session_token": session_token,
        "cited_chunk_ids": cited_chunk_ids,
        "message_content": message_content,
        "response_content": response_content,
        "response_time_ms": response_time_ms,
        "visitor_identifier": visitor_identifier,
        "is_from_lead_capture": is_from_lead_capture,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    agent_id: Union[int, float] = raw_data.agent_id
    workspace_id: Union[int, float] = raw_data.workspace_id
    session_token: str = raw_data.session_token
    visitor_identifier: str = raw_data.visitor_identifier
    message_role: str = raw_data.message_role
    message_content: str = raw_data.message_content
    response_content: str = raw_data.response_content
    cited_chunk_ids: str = raw_data.cited_chunk_ids
    token_usage: Union[int, float] = raw_data.token_usage
    response_time_ms: Union[int, float] = raw_data.response_time_ms
    is_from_lead_capture: Union[int, float] = raw_data.is_from_lead_capture
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "agent_id": agent_id,
            "token_usage": token_usage,
            "message_role": message_role,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "session_token": session_token,
            "cited_chunk_ids": cited_chunk_ids,
            "message_content": message_content,
            "response_content": response_content,
            "response_time_ms": response_time_ms,
            "visitor_identifier": visitor_identifier,
            "is_from_lead_capture": is_from_lead_capture,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
    }
    return res


async def get_crm_contact_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrmContactNotes)
    query = query.filter(and_(models.CrmContactNotes.id == id))

    crm_contact_notes_one = query.first()

    crm_contact_notes_one = (
        (
            crm_contact_notes_one.to_dict()
            if hasattr(crm_contact_notes_one, "to_dict")
            else vars(crm_contact_notes_one)
        )
        if crm_contact_notes_one
        else crm_contact_notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_contact_notes_one": crm_contact_notes_one},
    }
    return res


async def post_crm_contact_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostCrmContactNotes,
):
    contact_id: Union[int, float] = raw_data.contact_id
    workspace_id: Union[int, float] = raw_data.workspace_id
    author_user_id: Union[int, float] = raw_data.author_user_id
    note_content: str = raw_data.note_content
    note_type: str = raw_data.note_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note_type": note_type,
        "contact_id": contact_id,
        "note_content": note_content,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "author_user_id": author_user_id,
    }
    new_crm_contact_notes = models.CrmContactNotes(**record_to_be_added)
    db.add(new_crm_contact_notes)
    db.commit()
    db.refresh(new_crm_contact_notes)
    crm_contact_notes_inserted_record = new_crm_contact_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "crm_contact_notes_inserted_record": crm_contact_notes_inserted_record
        },
    }
    return res


async def put_crm_contact_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCrmContactNotesId,
):
    id: str = raw_data.id
    contact_id: Union[int, float] = raw_data.contact_id
    workspace_id: Union[int, float] = raw_data.workspace_id
    author_user_id: Union[int, float] = raw_data.author_user_id
    note_content: str = raw_data.note_content
    note_type: str = raw_data.note_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CrmContactNotes)
    query = query.filter(and_(models.CrmContactNotes.id == id))
    crm_contact_notes_edited_record = query.first()

    if crm_contact_notes_edited_record:
        for key, value in {
            "id": id,
            "note_type": note_type,
            "contact_id": contact_id,
            "note_content": note_content,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "author_user_id": author_user_id,
        }.items():
            setattr(crm_contact_notes_edited_record, key, value)

        db.commit()

        db.refresh(crm_contact_notes_edited_record)

        crm_contact_notes_edited_record = (
            crm_contact_notes_edited_record.to_dict()
            if hasattr(crm_contact_notes_edited_record, "to_dict")
            else vars(crm_contact_notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_contact_notes_edited_record": crm_contact_notes_edited_record},
    }
    return res


async def delete_crm_contact_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrmContactNotes)
    query = query.filter(and_(models.CrmContactNotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        crm_contact_notes_deleted = record_to_delete.to_dict()
    else:
        crm_contact_notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_contact_notes_deleted": crm_contact_notes_deleted},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    phone_number: str = raw_data.phone_number
    timezone: str = raw_data.timezone
    email_notifications_enabled: Union[int, float] = (
        raw_data.email_notifications_enabled
    )
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "timezone": timezone,
        "full_name": full_name,
        "avatar_url": avatar_url,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "email_notifications_enabled": email_notifications_enabled,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    phone_number: str = raw_data.phone_number
    timezone: str = raw_data.timezone
    email_notifications_enabled: Union[int, float] = (
        raw_data.email_notifications_enabled
    )
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "timezone": timezone,
            "full_name": full_name,
            "avatar_url": avatar_url,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "email_notifications_enabled": email_notifications_enabled,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def get_analytics_events(
    request: Request,
    db: Session,
):

    query = db.query(models.AnalyticsEvents)

    analytics_events_all = query.all()
    analytics_events_all = (
        [new_data.to_dict() for new_data in analytics_events_all]
        if analytics_events_all
        else analytics_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_events_all": analytics_events_all},
    }
    return res


async def get_content_items(
    request: Request,
    db: Session,
):

    query = db.query(models.ContentItems)

    content_items_all = query.all()
    content_items_all = (
        [new_data.to_dict() for new_data in content_items_all]
        if content_items_all
        else content_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_items_all": content_items_all},
    }
    return res


async def get_webhook_configs(
    request: Request,
    db: Session,
):

    query = db.query(models.WebhookConfigs)

    webhook_configs_all = query.all()
    webhook_configs_all = (
        [new_data.to_dict() for new_data in webhook_configs_all]
        if webhook_configs_all
        else webhook_configs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"webhook_configs_all": webhook_configs_all},
    }
    return res


async def get_webhook_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WebhookConfigs)
    query = query.filter(and_(models.WebhookConfigs.id == id))

    webhook_configs_one = query.first()

    webhook_configs_one = (
        (
            webhook_configs_one.to_dict()
            if hasattr(webhook_configs_one, "to_dict")
            else vars(webhook_configs_one)
        )
        if webhook_configs_one
        else webhook_configs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"webhook_configs_one": webhook_configs_one},
    }
    return res


async def post_webhook_configs(
    request: Request,
    db: Session,
    raw_data: schemas.PostWebhookConfigs,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    webhook_name: str = raw_data.webhook_name
    webhook_url: str = raw_data.webhook_url
    trigger_events: str = raw_data.trigger_events
    secret_token: str = raw_data.secret_token
    is_active: Union[int, float] = raw_data.is_active
    last_triggered_at_dt: str = convert_to_datetime(raw_data.last_triggered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "webhook_url": webhook_url,
        "secret_token": secret_token,
        "webhook_name": webhook_name,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "trigger_events": trigger_events,
        "last_triggered_at_dt": last_triggered_at_dt,
    }
    new_webhook_configs = models.WebhookConfigs(**record_to_be_added)
    db.add(new_webhook_configs)
    db.commit()
    db.refresh(new_webhook_configs)
    webhook_configs_inserted_record = new_webhook_configs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"webhook_configs_inserted_record": webhook_configs_inserted_record},
    }
    return res


async def put_webhook_configs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWebhookConfigsId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    webhook_name: str = raw_data.webhook_name
    webhook_url: str = raw_data.webhook_url
    trigger_events: str = raw_data.trigger_events
    secret_token: str = raw_data.secret_token
    is_active: Union[int, float] = raw_data.is_active
    last_triggered_at_dt: str = convert_to_datetime(raw_data.last_triggered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.WebhookConfigs)
    query = query.filter(and_(models.WebhookConfigs.id == id))
    webhook_configs_edited_record = query.first()

    if webhook_configs_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "webhook_url": webhook_url,
            "secret_token": secret_token,
            "webhook_name": webhook_name,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "trigger_events": trigger_events,
            "last_triggered_at_dt": last_triggered_at_dt,
        }.items():
            setattr(webhook_configs_edited_record, key, value)

        db.commit()

        db.refresh(webhook_configs_edited_record)

        webhook_configs_edited_record = (
            webhook_configs_edited_record.to_dict()
            if hasattr(webhook_configs_edited_record, "to_dict")
            else vars(webhook_configs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"webhook_configs_edited_record": webhook_configs_edited_record},
    }
    return res


async def post_content_templates(
    request: Request,
    db: Session,
    raw_data: schemas.PostContentTemplates,
):
    template_name: str = raw_data.template_name
    content_type: str = raw_data.content_type
    description: str = raw_data.description
    prompt_template: str = raw_data.prompt_template
    input_fields_json: str = raw_data.input_fields_json
    default_tone: str = raw_data.default_tone
    default_audience: str = raw_data.default_audience
    is_active: Union[int, float] = raw_data.is_active
    usage_count: Union[int, float] = raw_data.usage_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "description": description,
        "usage_count": usage_count,
        "content_type": content_type,
        "default_tone": default_tone,
        "created_at_dt": created_at_dt,
        "template_name": template_name,
        "updated_at_dt": updated_at_dt,
        "prompt_template": prompt_template,
        "default_audience": default_audience,
        "input_fields_json": input_fields_json,
    }
    new_content_templates = models.ContentTemplates(**record_to_be_added)
    db.add(new_content_templates)
    db.commit()
    db.refresh(new_content_templates)
    content_templates_inserted_record = new_content_templates.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "content_templates_inserted_record": content_templates_inserted_record
        },
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_analytics_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AnalyticsEvents)
    query = query.filter(and_(models.AnalyticsEvents.id == id))

    analytics_events_one = query.first()

    analytics_events_one = (
        (
            analytics_events_one.to_dict()
            if hasattr(analytics_events_one, "to_dict")
            else vars(analytics_events_one)
        )
        if analytics_events_one
        else analytics_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_events_one": analytics_events_one},
    }
    return res


async def post_analytics_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostAnalyticsEvents,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    event_type: str = raw_data.event_type
    event_category: str = raw_data.event_category
    event_data_json: str = raw_data.event_data_json
    agent_id: Union[int, float] = raw_data.agent_id
    user_id: Union[int, float] = raw_data.user_id
    session_id: str = raw_data.session_id
    occurred_at_dt: str = convert_to_datetime(raw_data.occurred_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "agent_id": agent_id,
        "event_type": event_type,
        "session_id": session_id,
        "workspace_id": workspace_id,
        "event_category": event_category,
        "occurred_at_dt": occurred_at_dt,
        "event_data_json": event_data_json,
    }
    new_analytics_events = models.AnalyticsEvents(**record_to_be_added)
    db.add(new_analytics_events)
    db.commit()
    db.refresh(new_analytics_events)
    analytics_events_inserted_record = new_analytics_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_events_inserted_record": analytics_events_inserted_record},
    }
    return res


async def put_analytics_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAnalyticsEventsId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    event_type: str = raw_data.event_type
    event_category: str = raw_data.event_category
    event_data_json: str = raw_data.event_data_json
    agent_id: Union[int, float] = raw_data.agent_id
    user_id: Union[int, float] = raw_data.user_id
    session_id: str = raw_data.session_id
    occurred_at_dt: str = convert_to_datetime(raw_data.occurred_at_dt)

    query = db.query(models.AnalyticsEvents)
    query = query.filter(and_(models.AnalyticsEvents.id == id))
    analytics_events_edited_record = query.first()

    if analytics_events_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "agent_id": agent_id,
            "event_type": event_type,
            "session_id": session_id,
            "workspace_id": workspace_id,
            "event_category": event_category,
            "occurred_at_dt": occurred_at_dt,
            "event_data_json": event_data_json,
        }.items():
            setattr(analytics_events_edited_record, key, value)

        db.commit()

        db.refresh(analytics_events_edited_record)

        analytics_events_edited_record = (
            analytics_events_edited_record.to_dict()
            if hasattr(analytics_events_edited_record, "to_dict")
            else vars(analytics_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_events_edited_record": analytics_events_edited_record},
    }
    return res


async def delete_analytics_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AnalyticsEvents)
    query = query.filter(and_(models.AnalyticsEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        analytics_events_deleted = record_to_delete.to_dict()
    else:
        analytics_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_events_deleted": analytics_events_deleted},
    }
    return res


async def get_content_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContentItems)
    query = query.filter(and_(models.ContentItems.id == id))

    content_items_one = query.first()

    content_items_one = (
        (
            content_items_one.to_dict()
            if hasattr(content_items_one, "to_dict")
            else vars(content_items_one)
        )
        if content_items_one
        else content_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_items_one": content_items_one},
    }
    return res


async def post_content_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostContentItems,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    content_type: str = raw_data.content_type
    template_id: Union[int, float] = raw_data.template_id
    item_title: str = raw_data.item_title
    prompt_inputs_json: str = raw_data.prompt_inputs_json
    generated_content: str = raw_data.generated_content
    tone_used: str = raw_data.tone_used
    target_audience: str = raw_data.target_audience
    keywords: str = raw_data.keywords
    status: str = raw_data.status
    word_count: Union[int, float] = raw_data.word_count
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "keywords": keywords,
        "tone_used": tone_used,
        "item_title": item_title,
        "word_count": word_count,
        "template_id": template_id,
        "content_type": content_type,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "target_audience": target_audience,
        "generated_content": generated_content,
        "created_by_user_id": created_by_user_id,
        "prompt_inputs_json": prompt_inputs_json,
    }
    new_content_items = models.ContentItems(**record_to_be_added)
    db.add(new_content_items)
    db.commit()
    db.refresh(new_content_items)
    content_items_inserted_record = new_content_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_items_inserted_record": content_items_inserted_record},
    }
    return res


async def put_content_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContentItemsId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    content_type: str = raw_data.content_type
    template_id: Union[int, float] = raw_data.template_id
    item_title: str = raw_data.item_title
    prompt_inputs_json: str = raw_data.prompt_inputs_json
    generated_content: str = raw_data.generated_content
    tone_used: str = raw_data.tone_used
    target_audience: str = raw_data.target_audience
    keywords: str = raw_data.keywords
    status: str = raw_data.status
    word_count: Union[int, float] = raw_data.word_count
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ContentItems)
    query = query.filter(and_(models.ContentItems.id == id))
    content_items_edited_record = query.first()

    if content_items_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "keywords": keywords,
            "tone_used": tone_used,
            "item_title": item_title,
            "word_count": word_count,
            "template_id": template_id,
            "content_type": content_type,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "target_audience": target_audience,
            "generated_content": generated_content,
            "created_by_user_id": created_by_user_id,
            "prompt_inputs_json": prompt_inputs_json,
        }.items():
            setattr(content_items_edited_record, key, value)

        db.commit()

        db.refresh(content_items_edited_record)

        content_items_edited_record = (
            content_items_edited_record.to_dict()
            if hasattr(content_items_edited_record, "to_dict")
            else vars(content_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_items_edited_record": content_items_edited_record},
    }
    return res


async def delete_content_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContentItems)
    query = query.filter(and_(models.ContentItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        content_items_deleted = record_to_delete.to_dict()
    else:
        content_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_items_deleted": content_items_deleted},
    }
    return res


async def delete_webhook_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WebhookConfigs)
    query = query.filter(and_(models.WebhookConfigs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        webhook_configs_deleted = record_to_delete.to_dict()
    else:
        webhook_configs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"webhook_configs_deleted": webhook_configs_deleted},
    }
    return res


async def get_crm_contacts(
    request: Request,
    db: Session,
):

    query = db.query(models.CrmContacts)

    crm_contacts_all = query.all()
    crm_contacts_all = (
        [new_data.to_dict() for new_data in crm_contacts_all]
        if crm_contacts_all
        else crm_contacts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_contacts_all": crm_contacts_all},
    }
    return res


async def get_crm_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrmContacts)
    query = query.filter(and_(models.CrmContacts.id == id))

    crm_contacts_one = query.first()

    crm_contacts_one = (
        (
            crm_contacts_one.to_dict()
            if hasattr(crm_contacts_one, "to_dict")
            else vars(crm_contacts_one)
        )
        if crm_contacts_one
        else crm_contacts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_contacts_one": crm_contacts_one},
    }
    return res


async def post_crm_contacts(
    request: Request,
    db: Session,
    raw_data: schemas.PostCrmContacts,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    source_agent_id: Union[int, float] = raw_data.source_agent_id
    contact_type: str = raw_data.contact_type
    full_name: str = raw_data.full_name
    email_address: str = raw_data.email_address
    phone_number: str = raw_data.phone_number
    company_name: str = raw_data.company_name
    job_title: str = raw_data.job_title
    contact_status: str = raw_data.contact_status
    lead_source: str = raw_data.lead_source
    lead_score: Union[int, float] = raw_data.lead_score
    assigned_to_user_id: Union[int, float] = raw_data.assigned_to_user_id
    last_interaction_at_dt: str = convert_to_datetime(raw_data.last_interaction_at_dt)
    converted_to_customer_at_dt: str = convert_to_datetime(
        raw_data.converted_to_customer_at_dt
    )
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "full_name": full_name,
        "job_title": job_title,
        "lead_score": lead_score,
        "lead_source": lead_source,
        "company_name": company_name,
        "contact_type": contact_type,
        "phone_number": phone_number,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "email_address": email_address,
        "updated_at_dt": updated_at_dt,
        "contact_status": contact_status,
        "source_agent_id": source_agent_id,
        "assigned_to_user_id": assigned_to_user_id,
        "last_interaction_at_dt": last_interaction_at_dt,
        "converted_to_customer_at_dt": converted_to_customer_at_dt,
    }
    new_crm_contacts = models.CrmContacts(**record_to_be_added)
    db.add(new_crm_contacts)
    db.commit()
    db.refresh(new_crm_contacts)
    crm_contacts_inserted_record = new_crm_contacts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_contacts_inserted_record": crm_contacts_inserted_record},
    }
    return res


async def get_subscription_plans(
    request: Request,
    db: Session,
):

    query = db.query(models.SubscriptionPlans)

    subscription_plans_all = query.all()
    subscription_plans_all = (
        [new_data.to_dict() for new_data in subscription_plans_all]
        if subscription_plans_all
        else subscription_plans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_all": subscription_plans_all},
    }
    return res


async def put_crm_contacts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCrmContactsId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    source_agent_id: Union[int, float] = raw_data.source_agent_id
    contact_type: str = raw_data.contact_type
    full_name: str = raw_data.full_name
    email_address: str = raw_data.email_address
    phone_number: str = raw_data.phone_number
    company_name: str = raw_data.company_name
    job_title: str = raw_data.job_title
    contact_status: str = raw_data.contact_status
    lead_source: str = raw_data.lead_source
    lead_score: Union[int, float] = raw_data.lead_score
    assigned_to_user_id: Union[int, float] = raw_data.assigned_to_user_id
    last_interaction_at_dt: str = convert_to_datetime(raw_data.last_interaction_at_dt)
    converted_to_customer_at_dt: str = convert_to_datetime(
        raw_data.converted_to_customer_at_dt
    )
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CrmContacts)
    query = query.filter(and_(models.CrmContacts.id == id))
    crm_contacts_edited_record = query.first()

    if crm_contacts_edited_record:
        for key, value in {
            "id": id,
            "full_name": full_name,
            "job_title": job_title,
            "lead_score": lead_score,
            "lead_source": lead_source,
            "company_name": company_name,
            "contact_type": contact_type,
            "phone_number": phone_number,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "email_address": email_address,
            "updated_at_dt": updated_at_dt,
            "contact_status": contact_status,
            "source_agent_id": source_agent_id,
            "assigned_to_user_id": assigned_to_user_id,
            "last_interaction_at_dt": last_interaction_at_dt,
            "converted_to_customer_at_dt": converted_to_customer_at_dt,
        }.items():
            setattr(crm_contacts_edited_record, key, value)

        db.commit()

        db.refresh(crm_contacts_edited_record)

        crm_contacts_edited_record = (
            crm_contacts_edited_record.to_dict()
            if hasattr(crm_contacts_edited_record, "to_dict")
            else vars(crm_contacts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_contacts_edited_record": crm_contacts_edited_record},
    }
    return res


async def delete_crm_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrmContacts)
    query = query.filter(and_(models.CrmContacts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        crm_contacts_deleted = record_to_delete.to_dict()
    else:
        crm_contacts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_contacts_deleted": crm_contacts_deleted},
    }
    return res


async def get_content_templates(
    request: Request,
    db: Session,
):

    query = db.query(models.ContentTemplates)

    content_templates_all = query.all()
    content_templates_all = (
        [new_data.to_dict() for new_data in content_templates_all]
        if content_templates_all
        else content_templates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_templates_all": content_templates_all},
    }
    return res


async def get_content_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContentTemplates)
    query = query.filter(and_(models.ContentTemplates.id == id))

    content_templates_one = query.first()

    content_templates_one = (
        (
            content_templates_one.to_dict()
            if hasattr(content_templates_one, "to_dict")
            else vars(content_templates_one)
        )
        if content_templates_one
        else content_templates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_templates_one": content_templates_one},
    }
    return res


async def put_content_templates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContentTemplatesId,
):
    id: str = raw_data.id
    template_name: str = raw_data.template_name
    content_type: str = raw_data.content_type
    description: str = raw_data.description
    prompt_template: str = raw_data.prompt_template
    input_fields_json: str = raw_data.input_fields_json
    default_tone: str = raw_data.default_tone
    default_audience: str = raw_data.default_audience
    is_active: Union[int, float] = raw_data.is_active
    usage_count: Union[int, float] = raw_data.usage_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ContentTemplates)
    query = query.filter(and_(models.ContentTemplates.id == id))
    content_templates_edited_record = query.first()

    if content_templates_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "description": description,
            "usage_count": usage_count,
            "content_type": content_type,
            "default_tone": default_tone,
            "created_at_dt": created_at_dt,
            "template_name": template_name,
            "updated_at_dt": updated_at_dt,
            "prompt_template": prompt_template,
            "default_audience": default_audience,
            "input_fields_json": input_fields_json,
        }.items():
            setattr(content_templates_edited_record, key, value)

        db.commit()

        db.refresh(content_templates_edited_record)

        content_templates_edited_record = (
            content_templates_edited_record.to_dict()
            if hasattr(content_templates_edited_record, "to_dict")
            else vars(content_templates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_templates_edited_record": content_templates_edited_record},
    }
    return res


async def delete_content_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContentTemplates)
    query = query.filter(and_(models.ContentTemplates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        content_templates_deleted = record_to_delete.to_dict()
    else:
        content_templates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_templates_deleted": content_templates_deleted},
    }
    return res


async def get_agents(
    request: Request,
    db: Session,
):

    query = db.query(models.Agents)

    agents_all = query.all()
    agents_all = (
        [new_data.to_dict() for new_data in agents_all] if agents_all else agents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agents_all": agents_all},
    }
    return res


async def get_agents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Agents)
    query = query.filter(and_(models.Agents.id == id))

    agents_one = query.first()

    agents_one = (
        (agents_one.to_dict() if hasattr(agents_one, "to_dict") else vars(agents_one))
        if agents_one
        else agents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agents_one": agents_one},
    }
    return res


async def get_usage_records(
    request: Request,
    db: Session,
):

    query = db.query(models.UsageRecords)

    usage_records_all = query.all()
    usage_records_all = (
        [new_data.to_dict() for new_data in usage_records_all]
        if usage_records_all
        else usage_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"usage_records_all": usage_records_all},
    }
    return res


async def get_subscription_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))

    subscription_plans_one = query.first()

    subscription_plans_one = (
        (
            subscription_plans_one.to_dict()
            if hasattr(subscription_plans_one, "to_dict")
            else vars(subscription_plans_one)
        )
        if subscription_plans_one
        else subscription_plans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_one": subscription_plans_one},
    }
    return res


async def post_subscription_plans(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptionPlans,
):
    plan_name: str = raw_data.plan_name
    display_name: str = raw_data.display_name
    monthly_price_cents: Union[int, float] = raw_data.monthly_price_cents
    yearly_price_cents: Union[int, float] = raw_data.yearly_price_cents
    max_agents: Union[int, float] = raw_data.max_agents
    max_knowledge_sources: Union[int, float] = raw_data.max_knowledge_sources
    max_messages_per_month: Union[int, float] = raw_data.max_messages_per_month
    max_content_generations_per_month: Union[int, float] = (
        raw_data.max_content_generations_per_month
    )
    max_team_members: Union[int, float] = raw_data.max_team_members
    features_json: str = raw_data.features_json
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "plan_name": plan_name,
        "max_agents": max_agents,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "features_json": features_json,
        "max_team_members": max_team_members,
        "yearly_price_cents": yearly_price_cents,
        "monthly_price_cents": monthly_price_cents,
        "max_knowledge_sources": max_knowledge_sources,
        "max_messages_per_month": max_messages_per_month,
        "max_content_generations_per_month": max_content_generations_per_month,
    }
    new_subscription_plans = models.SubscriptionPlans(**record_to_be_added)
    db.add(new_subscription_plans)
    db.commit()
    db.refresh(new_subscription_plans)
    subscription_plans_inserted_record = new_subscription_plans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "subscription_plans_inserted_record": subscription_plans_inserted_record
        },
    }
    return res


async def put_subscription_plans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionPlansId,
):
    id: str = raw_data.id
    plan_name: str = raw_data.plan_name
    display_name: str = raw_data.display_name
    monthly_price_cents: Union[int, float] = raw_data.monthly_price_cents
    yearly_price_cents: Union[int, float] = raw_data.yearly_price_cents
    max_agents: Union[int, float] = raw_data.max_agents
    max_knowledge_sources: Union[int, float] = raw_data.max_knowledge_sources
    max_messages_per_month: Union[int, float] = raw_data.max_messages_per_month
    max_content_generations_per_month: Union[int, float] = (
        raw_data.max_content_generations_per_month
    )
    max_team_members: Union[int, float] = raw_data.max_team_members
    features_json: str = raw_data.features_json
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))
    subscription_plans_edited_record = query.first()

    if subscription_plans_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "plan_name": plan_name,
            "max_agents": max_agents,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "features_json": features_json,
            "max_team_members": max_team_members,
            "yearly_price_cents": yearly_price_cents,
            "monthly_price_cents": monthly_price_cents,
            "max_knowledge_sources": max_knowledge_sources,
            "max_messages_per_month": max_messages_per_month,
            "max_content_generations_per_month": max_content_generations_per_month,
        }.items():
            setattr(subscription_plans_edited_record, key, value)

        db.commit()

        db.refresh(subscription_plans_edited_record)

        subscription_plans_edited_record = (
            subscription_plans_edited_record.to_dict()
            if hasattr(subscription_plans_edited_record, "to_dict")
            else vars(subscription_plans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_edited_record": subscription_plans_edited_record},
    }
    return res


async def delete_subscription_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscription_plans_deleted = record_to_delete.to_dict()
    else:
        subscription_plans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_deleted": subscription_plans_deleted},
    }
    return res


async def post_agents(
    request: Request,
    db: Session,
    raw_data: schemas.PostAgents,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    agent_name: str = raw_data.agent_name
    agent_type: str = raw_data.agent_type
    model_provider: str = raw_data.model_provider
    model_name: str = raw_data.model_name
    system_prompt: str = raw_data.system_prompt
    is_live: Union[int, float] = raw_data.is_live
    is_public: Union[int, float] = raw_data.is_public
    embed_token: str = raw_data.embed_token
    message_count: Union[int, float] = raw_data.message_count
    configuration_json: str = raw_data.configuration_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_live": is_live,
        "is_public": is_public,
        "agent_name": agent_name,
        "agent_type": agent_type,
        "model_name": model_name,
        "embed_token": embed_token,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "message_count": message_count,
        "system_prompt": system_prompt,
        "updated_at_dt": updated_at_dt,
        "model_provider": model_provider,
        "configuration_json": configuration_json,
    }
    new_agents = models.Agents(**record_to_be_added)
    db.add(new_agents)
    db.commit()
    db.refresh(new_agents)
    agents_inserted_record = new_agents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agents_inserted_record": agents_inserted_record},
    }
    return res


async def put_agents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAgentsId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    agent_name: str = raw_data.agent_name
    agent_type: str = raw_data.agent_type
    model_provider: str = raw_data.model_provider
    model_name: str = raw_data.model_name
    system_prompt: str = raw_data.system_prompt
    is_live: Union[int, float] = raw_data.is_live
    is_public: Union[int, float] = raw_data.is_public
    embed_token: str = raw_data.embed_token
    message_count: Union[int, float] = raw_data.message_count
    configuration_json: str = raw_data.configuration_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Agents)
    query = query.filter(and_(models.Agents.id == id))
    agents_edited_record = query.first()

    if agents_edited_record:
        for key, value in {
            "id": id,
            "is_live": is_live,
            "is_public": is_public,
            "agent_name": agent_name,
            "agent_type": agent_type,
            "model_name": model_name,
            "embed_token": embed_token,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "message_count": message_count,
            "system_prompt": system_prompt,
            "updated_at_dt": updated_at_dt,
            "model_provider": model_provider,
            "configuration_json": configuration_json,
        }.items():
            setattr(agents_edited_record, key, value)

        db.commit()

        db.refresh(agents_edited_record)

        agents_edited_record = (
            agents_edited_record.to_dict()
            if hasattr(agents_edited_record, "to_dict")
            else vars(agents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agents_edited_record": agents_edited_record},
    }
    return res


async def delete_agents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Agents)
    query = query.filter(and_(models.Agents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        agents_deleted = record_to_delete.to_dict()
    else:
        agents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agents_deleted": agents_deleted},
    }
    return res


async def get_chat_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatSessions)

    chat_sessions_all = query.all()
    chat_sessions_all = (
        [new_data.to_dict() for new_data in chat_sessions_all]
        if chat_sessions_all
        else chat_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_all": chat_sessions_all},
    }
    return res


async def get_usage_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UsageRecords)
    query = query.filter(and_(models.UsageRecords.id == id))

    usage_records_one = query.first()

    usage_records_one = (
        (
            usage_records_one.to_dict()
            if hasattr(usage_records_one, "to_dict")
            else vars(usage_records_one)
        )
        if usage_records_one
        else usage_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"usage_records_one": usage_records_one},
    }
    return res


async def get_chat_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatSessions)
    query = query.filter(and_(models.ChatSessions.id == id))

    chat_sessions_one = query.first()

    chat_sessions_one = (
        (
            chat_sessions_one.to_dict()
            if hasattr(chat_sessions_one, "to_dict")
            else vars(chat_sessions_one)
        )
        if chat_sessions_one
        else chat_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_one": chat_sessions_one},
    }
    return res


async def post_chat_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatSessions,
):
    agent_id: Union[int, float] = raw_data.agent_id
    workspace_id: Union[int, float] = raw_data.workspace_id
    visitor_identifier: str = raw_data.visitor_identifier
    visitor_ip_address: str = raw_data.visitor_ip_address
    visitor_user_agent: str = raw_data.visitor_user_agent
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    message_count: Union[int, float] = raw_data.message_count
    is_converted_to_lead: Union[int, float] = raw_data.is_converted_to_lead

    record_to_be_added = {
        "agent_id": agent_id,
        "ended_at_dt": ended_at_dt,
        "workspace_id": workspace_id,
        "message_count": message_count,
        "started_at_dt": started_at_dt,
        "visitor_identifier": visitor_identifier,
        "visitor_ip_address": visitor_ip_address,
        "visitor_user_agent": visitor_user_agent,
        "is_converted_to_lead": is_converted_to_lead,
    }
    new_chat_sessions = models.ChatSessions(**record_to_be_added)
    db.add(new_chat_sessions)
    db.commit()
    db.refresh(new_chat_sessions)
    chat_sessions_inserted_record = new_chat_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_inserted_record": chat_sessions_inserted_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def post_usage_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsageRecords,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    usage_type: str = raw_data.usage_type
    usage_count: Union[int, float] = raw_data.usage_count
    usage_limit: Union[int, float] = raw_data.usage_limit
    billing_period_start_dt: str = convert_to_datetime(raw_data.billing_period_start_dt)
    billing_period_end_dt: str = convert_to_datetime(raw_data.billing_period_end_dt)
    reset_at_dt: str = convert_to_datetime(raw_data.reset_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "usage_type": usage_type,
        "reset_at_dt": reset_at_dt,
        "usage_count": usage_count,
        "usage_limit": usage_limit,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "billing_period_end_dt": billing_period_end_dt,
        "billing_period_start_dt": billing_period_start_dt,
    }
    new_usage_records = models.UsageRecords(**record_to_be_added)
    db.add(new_usage_records)
    db.commit()
    db.refresh(new_usage_records)
    usage_records_inserted_record = new_usage_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"usage_records_inserted_record": usage_records_inserted_record},
    }
    return res


async def put_usage_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsageRecordsId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    usage_type: str = raw_data.usage_type
    usage_count: Union[int, float] = raw_data.usage_count
    usage_limit: Union[int, float] = raw_data.usage_limit
    billing_period_start_dt: str = convert_to_datetime(raw_data.billing_period_start_dt)
    billing_period_end_dt: str = convert_to_datetime(raw_data.billing_period_end_dt)
    reset_at_dt: str = convert_to_datetime(raw_data.reset_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UsageRecords)
    query = query.filter(and_(models.UsageRecords.id == id))
    usage_records_edited_record = query.first()

    if usage_records_edited_record:
        for key, value in {
            "id": id,
            "usage_type": usage_type,
            "reset_at_dt": reset_at_dt,
            "usage_count": usage_count,
            "usage_limit": usage_limit,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "billing_period_end_dt": billing_period_end_dt,
            "billing_period_start_dt": billing_period_start_dt,
        }.items():
            setattr(usage_records_edited_record, key, value)

        db.commit()

        db.refresh(usage_records_edited_record)

        usage_records_edited_record = (
            usage_records_edited_record.to_dict()
            if hasattr(usage_records_edited_record, "to_dict")
            else vars(usage_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"usage_records_edited_record": usage_records_edited_record},
    }
    return res


async def delete_usage_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UsageRecords)
    query = query.filter(and_(models.UsageRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        usage_records_deleted = record_to_delete.to_dict()
    else:
        usage_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"usage_records_deleted": usage_records_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_crm_tickets(
    request: Request,
    db: Session,
):

    query = db.query(models.CrmTickets)

    crm_tickets_all = query.all()
    crm_tickets_all = (
        [new_data.to_dict() for new_data in crm_tickets_all]
        if crm_tickets_all
        else crm_tickets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_tickets_all": crm_tickets_all},
    }
    return res


async def get_crm_tickets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrmTickets)
    query = query.filter(and_(models.CrmTickets.id == id))

    crm_tickets_one = query.first()

    crm_tickets_one = (
        (
            crm_tickets_one.to_dict()
            if hasattr(crm_tickets_one, "to_dict")
            else vars(crm_tickets_one)
        )
        if crm_tickets_one
        else crm_tickets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_tickets_one": crm_tickets_one},
    }
    return res


async def post_crm_tickets(
    request: Request,
    db: Session,
    raw_data: schemas.PostCrmTickets,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    contact_id: Union[int, float] = raw_data.contact_id
    source_agent_id: Union[int, float] = raw_data.source_agent_id
    assigned_to_user_id: Union[int, float] = raw_data.assigned_to_user_id
    ticket_subject: str = raw_data.ticket_subject
    ticket_description: str = raw_data.ticket_description
    ticket_status: str = raw_data.ticket_status
    ticket_priority: str = raw_data.ticket_priority
    ticket_category: str = raw_data.ticket_category
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "contact_id": contact_id,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "ticket_status": ticket_status,
        "updated_at_dt": updated_at_dt,
        "resolved_at_dt": resolved_at_dt,
        "ticket_subject": ticket_subject,
        "source_agent_id": source_agent_id,
        "ticket_category": ticket_category,
        "ticket_priority": ticket_priority,
        "ticket_description": ticket_description,
        "assigned_to_user_id": assigned_to_user_id,
    }
    new_crm_tickets = models.CrmTickets(**record_to_be_added)
    db.add(new_crm_tickets)
    db.commit()
    db.refresh(new_crm_tickets)
    crm_tickets_inserted_record = new_crm_tickets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_tickets_inserted_record": crm_tickets_inserted_record},
    }
    return res


async def put_crm_tickets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCrmTicketsId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    contact_id: Union[int, float] = raw_data.contact_id
    source_agent_id: Union[int, float] = raw_data.source_agent_id
    assigned_to_user_id: Union[int, float] = raw_data.assigned_to_user_id
    ticket_subject: str = raw_data.ticket_subject
    ticket_description: str = raw_data.ticket_description
    ticket_status: str = raw_data.ticket_status
    ticket_priority: str = raw_data.ticket_priority
    ticket_category: str = raw_data.ticket_category
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CrmTickets)
    query = query.filter(and_(models.CrmTickets.id == id))
    crm_tickets_edited_record = query.first()

    if crm_tickets_edited_record:
        for key, value in {
            "id": id,
            "contact_id": contact_id,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "ticket_status": ticket_status,
            "updated_at_dt": updated_at_dt,
            "resolved_at_dt": resolved_at_dt,
            "ticket_subject": ticket_subject,
            "source_agent_id": source_agent_id,
            "ticket_category": ticket_category,
            "ticket_priority": ticket_priority,
            "ticket_description": ticket_description,
            "assigned_to_user_id": assigned_to_user_id,
        }.items():
            setattr(crm_tickets_edited_record, key, value)

        db.commit()

        db.refresh(crm_tickets_edited_record)

        crm_tickets_edited_record = (
            crm_tickets_edited_record.to_dict()
            if hasattr(crm_tickets_edited_record, "to_dict")
            else vars(crm_tickets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_tickets_edited_record": crm_tickets_edited_record},
    }
    return res


async def get_agent_configs(
    request: Request,
    db: Session,
):

    query = db.query(models.AgentConfigs)

    agent_configs_all = query.all()
    agent_configs_all = (
        [new_data.to_dict() for new_data in agent_configs_all]
        if agent_configs_all
        else agent_configs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_configs_all": agent_configs_all},
    }
    return res


async def get_ticket_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.TicketMessages)

    ticket_messages_all = query.all()
    ticket_messages_all = (
        [new_data.to_dict() for new_data in ticket_messages_all]
        if ticket_messages_all
        else ticket_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ticket_messages_all": ticket_messages_all},
    }
    return res


async def get_ticket_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TicketMessages)
    query = query.filter(and_(models.TicketMessages.id == id))

    ticket_messages_one = query.first()

    ticket_messages_one = (
        (
            ticket_messages_one.to_dict()
            if hasattr(ticket_messages_one, "to_dict")
            else vars(ticket_messages_one)
        )
        if ticket_messages_one
        else ticket_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ticket_messages_one": ticket_messages_one},
    }
    return res


async def post_ticket_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostTicketMessages,
):
    ticket_id: Union[int, float] = raw_data.ticket_id
    author_user_id: Union[int, float] = raw_data.author_user_id
    author_type: str = raw_data.author_type
    message_content: str = raw_data.message_content
    is_internal: Union[int, float] = raw_data.is_internal
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ticket_id": ticket_id,
        "author_type": author_type,
        "is_internal": is_internal,
        "created_at_dt": created_at_dt,
        "author_user_id": author_user_id,
        "message_content": message_content,
    }
    new_ticket_messages = models.TicketMessages(**record_to_be_added)
    db.add(new_ticket_messages)
    db.commit()
    db.refresh(new_ticket_messages)
    ticket_messages_inserted_record = new_ticket_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ticket_messages_inserted_record": ticket_messages_inserted_record},
    }
    return res


async def put_ticket_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTicketMessagesId,
):
    id: str = raw_data.id
    ticket_id: Union[int, float] = raw_data.ticket_id
    author_user_id: Union[int, float] = raw_data.author_user_id
    author_type: str = raw_data.author_type
    message_content: str = raw_data.message_content
    is_internal: Union[int, float] = raw_data.is_internal
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TicketMessages)
    query = query.filter(and_(models.TicketMessages.id == id))
    ticket_messages_edited_record = query.first()

    if ticket_messages_edited_record:
        for key, value in {
            "id": id,
            "ticket_id": ticket_id,
            "author_type": author_type,
            "is_internal": is_internal,
            "created_at_dt": created_at_dt,
            "author_user_id": author_user_id,
            "message_content": message_content,
        }.items():
            setattr(ticket_messages_edited_record, key, value)

        db.commit()

        db.refresh(ticket_messages_edited_record)

        ticket_messages_edited_record = (
            ticket_messages_edited_record.to_dict()
            if hasattr(ticket_messages_edited_record, "to_dict")
            else vars(ticket_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ticket_messages_edited_record": ticket_messages_edited_record},
    }
    return res


async def delete_ticket_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TicketMessages)
    query = query.filter(and_(models.TicketMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ticket_messages_deleted = record_to_delete.to_dict()
    else:
        ticket_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ticket_messages_deleted": ticket_messages_deleted},
    }
    return res


async def get_knowledge_chunks(
    request: Request,
    db: Session,
):

    query = db.query(models.KnowledgeChunks)

    knowledge_chunks_all = query.all()
    knowledge_chunks_all = (
        [new_data.to_dict() for new_data in knowledge_chunks_all]
        if knowledge_chunks_all
        else knowledge_chunks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"knowledge_chunks_all": knowledge_chunks_all},
    }
    return res


async def get_knowledge_sources(
    request: Request,
    db: Session,
):

    query = db.query(models.KnowledgeSources)

    knowledge_sources_all = query.all()
    knowledge_sources_all = (
        [new_data.to_dict() for new_data in knowledge_sources_all]
        if knowledge_sources_all
        else knowledge_sources_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"knowledge_sources_all": knowledge_sources_all},
    }
    return res


async def get_knowledge_chunks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.KnowledgeChunks)
    query = query.filter(and_(models.KnowledgeChunks.id == id))

    knowledge_chunks_one = query.first()

    knowledge_chunks_one = (
        (
            knowledge_chunks_one.to_dict()
            if hasattr(knowledge_chunks_one, "to_dict")
            else vars(knowledge_chunks_one)
        )
        if knowledge_chunks_one
        else knowledge_chunks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"knowledge_chunks_one": knowledge_chunks_one},
    }
    return res


async def get_knowledge_sources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.KnowledgeSources)
    query = query.filter(and_(models.KnowledgeSources.id == id))

    knowledge_sources_one = query.first()

    knowledge_sources_one = (
        (
            knowledge_sources_one.to_dict()
            if hasattr(knowledge_sources_one, "to_dict")
            else vars(knowledge_sources_one)
        )
        if knowledge_sources_one
        else knowledge_sources_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"knowledge_sources_one": knowledge_sources_one},
    }
    return res


async def post_knowledge_chunks(
    request: Request,
    db: Session,
    raw_data: schemas.PostKnowledgeChunks,
):
    knowledge_source_id: Union[int, float] = raw_data.knowledge_source_id
    workspace_id: Union[int, float] = raw_data.workspace_id
    chunk_text: str = raw_data.chunk_text
    chunk_index: Union[int, float] = raw_data.chunk_index
    source_page: Union[int, float] = raw_data.source_page
    source_section: str = raw_data.source_section
    embedding_vector_id: str = raw_data.embedding_vector_id
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "chunk_text": chunk_text,
        "chunk_index": chunk_index,
        "source_page": source_page,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "source_section": source_section,
        "embedding_vector_id": embedding_vector_id,
        "knowledge_source_id": knowledge_source_id,
    }
    new_knowledge_chunks = models.KnowledgeChunks(**record_to_be_added)
    db.add(new_knowledge_chunks)
    db.commit()
    db.refresh(new_knowledge_chunks)
    knowledge_chunks_inserted_record = new_knowledge_chunks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"knowledge_chunks_inserted_record": knowledge_chunks_inserted_record},
    }
    return res


async def put_chat_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatSessionsId,
):
    id: str = raw_data.id
    agent_id: Union[int, float] = raw_data.agent_id
    workspace_id: Union[int, float] = raw_data.workspace_id
    visitor_identifier: str = raw_data.visitor_identifier
    visitor_ip_address: str = raw_data.visitor_ip_address
    visitor_user_agent: str = raw_data.visitor_user_agent
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    message_count: Union[int, float] = raw_data.message_count
    is_converted_to_lead: Union[int, float] = raw_data.is_converted_to_lead

    query = db.query(models.ChatSessions)
    query = query.filter(and_(models.ChatSessions.id == id))
    chat_sessions_edited_record = query.first()

    if chat_sessions_edited_record:
        for key, value in {
            "id": id,
            "agent_id": agent_id,
            "ended_at_dt": ended_at_dt,
            "workspace_id": workspace_id,
            "message_count": message_count,
            "started_at_dt": started_at_dt,
            "visitor_identifier": visitor_identifier,
            "visitor_ip_address": visitor_ip_address,
            "visitor_user_agent": visitor_user_agent,
            "is_converted_to_lead": is_converted_to_lead,
        }.items():
            setattr(chat_sessions_edited_record, key, value)

        db.commit()

        db.refresh(chat_sessions_edited_record)

        chat_sessions_edited_record = (
            chat_sessions_edited_record.to_dict()
            if hasattr(chat_sessions_edited_record, "to_dict")
            else vars(chat_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_edited_record": chat_sessions_edited_record},
    }
    return res


async def get_workspace_api_keys(
    request: Request,
    db: Session,
):

    query = db.query(models.WorkspaceApiKeys)

    workspace_api_keys_all = query.all()
    workspace_api_keys_all = (
        [new_data.to_dict() for new_data in workspace_api_keys_all]
        if workspace_api_keys_all
        else workspace_api_keys_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_api_keys_all": workspace_api_keys_all},
    }
    return res


async def delete_chat_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatSessions)
    query = query.filter(and_(models.ChatSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_sessions_deleted = record_to_delete.to_dict()
    else:
        chat_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_deleted": chat_sessions_deleted},
    }
    return res


async def get_workspace_api_keys_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkspaceApiKeys)
    query = query.filter(and_(models.WorkspaceApiKeys.id == id))

    workspace_api_keys_one = query.first()

    workspace_api_keys_one = (
        (
            workspace_api_keys_one.to_dict()
            if hasattr(workspace_api_keys_one, "to_dict")
            else vars(workspace_api_keys_one)
        )
        if workspace_api_keys_one
        else workspace_api_keys_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_api_keys_one": workspace_api_keys_one},
    }
    return res


async def get_workspace_members(
    request: Request,
    db: Session,
):

    query = db.query(models.WorkspaceMembers)

    workspace_members_all = query.all()
    workspace_members_all = (
        [new_data.to_dict() for new_data in workspace_members_all]
        if workspace_members_all
        else workspace_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_members_all": workspace_members_all},
    }
    return res


async def post_knowledge_sources(
    request: Request,
    db: Session,
    raw_data: schemas.PostKnowledgeSources,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    source_type: str = raw_data.source_type
    source_name: str = raw_data.source_name
    file_url: str = raw_data.file_url
    crawl_url: str = raw_data.crawl_url
    status: str = raw_data.status
    chunk_count: Union[int, float] = raw_data.chunk_count
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    mime_type: str = raw_data.mime_type
    processing_error: str = raw_data.processing_error
    processed_at_dt: str = convert_to_datetime(raw_data.processed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "file_url": file_url,
        "crawl_url": crawl_url,
        "mime_type": mime_type,
        "chunk_count": chunk_count,
        "source_name": source_name,
        "source_type": source_type,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "file_size_bytes": file_size_bytes,
        "processed_at_dt": processed_at_dt,
        "processing_error": processing_error,
    }
    new_knowledge_sources = models.KnowledgeSources(**record_to_be_added)
    db.add(new_knowledge_sources)
    db.commit()
    db.refresh(new_knowledge_sources)
    knowledge_sources_inserted_record = new_knowledge_sources.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "knowledge_sources_inserted_record": knowledge_sources_inserted_record
        },
    }
    return res


async def put_knowledge_sources_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutKnowledgeSourcesId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    source_type: str = raw_data.source_type
    source_name: str = raw_data.source_name
    file_url: str = raw_data.file_url
    crawl_url: str = raw_data.crawl_url
    status: str = raw_data.status
    chunk_count: Union[int, float] = raw_data.chunk_count
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    mime_type: str = raw_data.mime_type
    processing_error: str = raw_data.processing_error
    processed_at_dt: str = convert_to_datetime(raw_data.processed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.KnowledgeSources)
    query = query.filter(and_(models.KnowledgeSources.id == id))
    knowledge_sources_edited_record = query.first()

    if knowledge_sources_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "file_url": file_url,
            "crawl_url": crawl_url,
            "mime_type": mime_type,
            "chunk_count": chunk_count,
            "source_name": source_name,
            "source_type": source_type,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "file_size_bytes": file_size_bytes,
            "processed_at_dt": processed_at_dt,
            "processing_error": processing_error,
        }.items():
            setattr(knowledge_sources_edited_record, key, value)

        db.commit()

        db.refresh(knowledge_sources_edited_record)

        knowledge_sources_edited_record = (
            knowledge_sources_edited_record.to_dict()
            if hasattr(knowledge_sources_edited_record, "to_dict")
            else vars(knowledge_sources_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"knowledge_sources_edited_record": knowledge_sources_edited_record},
    }
    return res


async def delete_knowledge_sources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.KnowledgeSources)
    query = query.filter(and_(models.KnowledgeSources.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        knowledge_sources_deleted = record_to_delete.to_dict()
    else:
        knowledge_sources_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"knowledge_sources_deleted": knowledge_sources_deleted},
    }
    return res


async def put_knowledge_chunks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutKnowledgeChunksId,
):
    id: str = raw_data.id
    knowledge_source_id: Union[int, float] = raw_data.knowledge_source_id
    workspace_id: Union[int, float] = raw_data.workspace_id
    chunk_text: str = raw_data.chunk_text
    chunk_index: Union[int, float] = raw_data.chunk_index
    source_page: Union[int, float] = raw_data.source_page
    source_section: str = raw_data.source_section
    embedding_vector_id: str = raw_data.embedding_vector_id
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.KnowledgeChunks)
    query = query.filter(and_(models.KnowledgeChunks.id == id))
    knowledge_chunks_edited_record = query.first()

    if knowledge_chunks_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "chunk_text": chunk_text,
            "chunk_index": chunk_index,
            "source_page": source_page,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "source_section": source_section,
            "embedding_vector_id": embedding_vector_id,
            "knowledge_source_id": knowledge_source_id,
        }.items():
            setattr(knowledge_chunks_edited_record, key, value)

        db.commit()

        db.refresh(knowledge_chunks_edited_record)

        knowledge_chunks_edited_record = (
            knowledge_chunks_edited_record.to_dict()
            if hasattr(knowledge_chunks_edited_record, "to_dict")
            else vars(knowledge_chunks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"knowledge_chunks_edited_record": knowledge_chunks_edited_record},
    }
    return res


async def delete_knowledge_chunks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.KnowledgeChunks)
    query = query.filter(and_(models.KnowledgeChunks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        knowledge_chunks_deleted = record_to_delete.to_dict()
    else:
        knowledge_chunks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"knowledge_chunks_deleted": knowledge_chunks_deleted},
    }
    return res


async def get_workspace_invitations(
    request: Request,
    db: Session,
):

    query = db.query(models.WorkspaceInvitations)

    workspace_invitations_all = query.all()
    workspace_invitations_all = (
        [new_data.to_dict() for new_data in workspace_invitations_all]
        if workspace_invitations_all
        else workspace_invitations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_invitations_all": workspace_invitations_all},
    }
    return res


async def get_workspace_invitations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkspaceInvitations)
    query = query.filter(and_(models.WorkspaceInvitations.id == id))

    workspace_invitations_one = query.first()

    workspace_invitations_one = (
        (
            workspace_invitations_one.to_dict()
            if hasattr(workspace_invitations_one, "to_dict")
            else vars(workspace_invitations_one)
        )
        if workspace_invitations_one
        else workspace_invitations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_invitations_one": workspace_invitations_one},
    }
    return res


async def post_workspace_api_keys(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkspaceApiKeys,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    provider_name: str = raw_data.provider_name
    encrypted_key_value: str = raw_data.encrypted_key_value
    key_label: str = raw_data.key_label
    is_active: Union[int, float] = raw_data.is_active
    last_used_at_dt: str = convert_to_datetime(raw_data.last_used_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "key_label": key_label,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "provider_name": provider_name,
        "updated_at_dt": updated_at_dt,
        "last_used_at_dt": last_used_at_dt,
        "encrypted_key_value": encrypted_key_value,
    }
    new_workspace_api_keys = models.WorkspaceApiKeys(**record_to_be_added)
    db.add(new_workspace_api_keys)
    db.commit()
    db.refresh(new_workspace_api_keys)
    workspace_api_keys_inserted_record = new_workspace_api_keys.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "workspace_api_keys_inserted_record": workspace_api_keys_inserted_record
        },
    }
    return res


async def put_workspace_api_keys_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkspaceApiKeysId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    provider_name: str = raw_data.provider_name
    encrypted_key_value: str = raw_data.encrypted_key_value
    key_label: str = raw_data.key_label
    is_active: Union[int, float] = raw_data.is_active
    last_used_at_dt: str = convert_to_datetime(raw_data.last_used_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.WorkspaceApiKeys)
    query = query.filter(and_(models.WorkspaceApiKeys.id == id))
    workspace_api_keys_edited_record = query.first()

    if workspace_api_keys_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "key_label": key_label,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "provider_name": provider_name,
            "updated_at_dt": updated_at_dt,
            "last_used_at_dt": last_used_at_dt,
            "encrypted_key_value": encrypted_key_value,
        }.items():
            setattr(workspace_api_keys_edited_record, key, value)

        db.commit()

        db.refresh(workspace_api_keys_edited_record)

        workspace_api_keys_edited_record = (
            workspace_api_keys_edited_record.to_dict()
            if hasattr(workspace_api_keys_edited_record, "to_dict")
            else vars(workspace_api_keys_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_api_keys_edited_record": workspace_api_keys_edited_record},
    }
    return res


async def delete_workspace_api_keys_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkspaceApiKeys)
    query = query.filter(and_(models.WorkspaceApiKeys.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        workspace_api_keys_deleted = record_to_delete.to_dict()
    else:
        workspace_api_keys_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_api_keys_deleted": workspace_api_keys_deleted},
    }
    return res


async def get_workspaces(
    request: Request,
    db: Session,
):

    query = db.query(models.Workspaces)

    workspaces_all = query.all()
    workspaces_all = (
        [new_data.to_dict() for new_data in workspaces_all]
        if workspaces_all
        else workspaces_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspaces_all": workspaces_all},
    }
    return res


async def get_workspaces_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Workspaces)
    query = query.filter(and_(models.Workspaces.id == id))

    workspaces_one = query.first()

    workspaces_one = (
        (
            workspaces_one.to_dict()
            if hasattr(workspaces_one, "to_dict")
            else vars(workspaces_one)
        )
        if workspaces_one
        else workspaces_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspaces_one": workspaces_one},
    }
    return res


async def delete_crm_tickets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrmTickets)
    query = query.filter(and_(models.CrmTickets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        crm_tickets_deleted = record_to_delete.to_dict()
    else:
        crm_tickets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_tickets_deleted": crm_tickets_deleted},
    }
    return res


async def get_agent_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AgentConfigs)
    query = query.filter(and_(models.AgentConfigs.id == id))

    agent_configs_one = query.first()

    agent_configs_one = (
        (
            agent_configs_one.to_dict()
            if hasattr(agent_configs_one, "to_dict")
            else vars(agent_configs_one)
        )
        if agent_configs_one
        else agent_configs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_configs_one": agent_configs_one},
    }
    return res


async def get_content_variants(
    request: Request,
    db: Session,
):

    query = db.query(models.ContentVariants)

    content_variants_all = query.all()
    content_variants_all = (
        [new_data.to_dict() for new_data in content_variants_all]
        if content_variants_all
        else content_variants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_variants_all": content_variants_all},
    }
    return res


async def post_agent_configs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAgentConfigs,
):
    agent_id: Union[int, float] = raw_data.agent_id
    temperature: float = raw_data.temperature
    max_tokens: Union[int, float] = raw_data.max_tokens
    top_p: float = raw_data.top_p
    response_format: str = raw_data.response_format
    enable_citations: Union[int, float] = raw_data.enable_citations
    citation_count: Union[int, float] = raw_data.citation_count
    fallback_response: str = raw_data.fallback_response
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "top_p": top_p,
        "agent_id": agent_id,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "citation_count": citation_count,
        "response_format": response_format,
        "enable_citations": enable_citations,
        "fallback_response": fallback_response,
    }
    new_agent_configs = models.AgentConfigs(**record_to_be_added)
    db.add(new_agent_configs)
    db.commit()
    db.refresh(new_agent_configs)
    agent_configs_inserted_record = new_agent_configs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_configs_inserted_record": agent_configs_inserted_record},
    }
    return res


async def put_agent_configs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAgentConfigsId,
):
    id: str = raw_data.id
    agent_id: Union[int, float] = raw_data.agent_id
    temperature: float = raw_data.temperature
    max_tokens: Union[int, float] = raw_data.max_tokens
    top_p: float = raw_data.top_p
    response_format: str = raw_data.response_format
    enable_citations: Union[int, float] = raw_data.enable_citations
    citation_count: Union[int, float] = raw_data.citation_count
    fallback_response: str = raw_data.fallback_response
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AgentConfigs)
    query = query.filter(and_(models.AgentConfigs.id == id))
    agent_configs_edited_record = query.first()

    if agent_configs_edited_record:
        for key, value in {
            "id": id,
            "top_p": top_p,
            "agent_id": agent_id,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "citation_count": citation_count,
            "response_format": response_format,
            "enable_citations": enable_citations,
            "fallback_response": fallback_response,
        }.items():
            setattr(agent_configs_edited_record, key, value)

        db.commit()

        db.refresh(agent_configs_edited_record)

        agent_configs_edited_record = (
            agent_configs_edited_record.to_dict()
            if hasattr(agent_configs_edited_record, "to_dict")
            else vars(agent_configs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_configs_edited_record": agent_configs_edited_record},
    }
    return res


async def get_workspace_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.WorkspaceSettings)

    workspace_settings_all = query.all()
    workspace_settings_all = (
        [new_data.to_dict() for new_data in workspace_settings_all]
        if workspace_settings_all
        else workspace_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_settings_all": workspace_settings_all},
    }
    return res


async def get_content_variants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContentVariants)
    query = query.filter(and_(models.ContentVariants.id == id))

    content_variants_one = query.first()

    content_variants_one = (
        (
            content_variants_one.to_dict()
            if hasattr(content_variants_one, "to_dict")
            else vars(content_variants_one)
        )
        if content_variants_one
        else content_variants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_variants_one": content_variants_one},
    }
    return res


async def post_content_variants(
    request: Request,
    db: Session,
    raw_data: schemas.PostContentVariants,
):
    content_item_id: Union[int, float] = raw_data.content_item_id
    variant_index: Union[int, float] = raw_data.variant_index
    variant_content: str = raw_data.variant_content
    is_selected: Union[int, float] = raw_data.is_selected
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_selected": is_selected,
        "created_at_dt": created_at_dt,
        "variant_index": variant_index,
        "content_item_id": content_item_id,
        "variant_content": variant_content,
    }
    new_content_variants = models.ContentVariants(**record_to_be_added)
    db.add(new_content_variants)
    db.commit()
    db.refresh(new_content_variants)
    content_variants_inserted_record = new_content_variants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_variants_inserted_record": content_variants_inserted_record},
    }
    return res


async def put_content_variants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContentVariantsId,
):
    id: str = raw_data.id
    content_item_id: Union[int, float] = raw_data.content_item_id
    variant_index: Union[int, float] = raw_data.variant_index
    variant_content: str = raw_data.variant_content
    is_selected: Union[int, float] = raw_data.is_selected
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ContentVariants)
    query = query.filter(and_(models.ContentVariants.id == id))
    content_variants_edited_record = query.first()

    if content_variants_edited_record:
        for key, value in {
            "id": id,
            "is_selected": is_selected,
            "created_at_dt": created_at_dt,
            "variant_index": variant_index,
            "content_item_id": content_item_id,
            "variant_content": variant_content,
        }.items():
            setattr(content_variants_edited_record, key, value)

        db.commit()

        db.refresh(content_variants_edited_record)

        content_variants_edited_record = (
            content_variants_edited_record.to_dict()
            if hasattr(content_variants_edited_record, "to_dict")
            else vars(content_variants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_variants_edited_record": content_variants_edited_record},
    }
    return res


async def delete_content_variants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContentVariants)
    query = query.filter(and_(models.ContentVariants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        content_variants_deleted = record_to_delete.to_dict()
    else:
        content_variants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"content_variants_deleted": content_variants_deleted},
    }
    return res


async def delete_agent_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AgentConfigs)
    query = query.filter(and_(models.AgentConfigs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        agent_configs_deleted = record_to_delete.to_dict()
    else:
        agent_configs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"agent_configs_deleted": agent_configs_deleted},
    }
    return res


async def get_workspace_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkspaceMembers)
    query = query.filter(and_(models.WorkspaceMembers.id == id))

    workspace_members_one = query.first()

    workspace_members_one = (
        (
            workspace_members_one.to_dict()
            if hasattr(workspace_members_one, "to_dict")
            else vars(workspace_members_one)
        )
        if workspace_members_one
        else workspace_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_members_one": workspace_members_one},
    }
    return res


async def post_workspace_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkspaceMembers,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    invited_by_user_id: Union[int, float] = raw_data.invited_by_user_id
    accepted_at_dt: str = convert_to_datetime(raw_data.accepted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "accepted_at_dt": accepted_at_dt,
        "invited_by_user_id": invited_by_user_id,
    }
    new_workspace_members = models.WorkspaceMembers(**record_to_be_added)
    db.add(new_workspace_members)
    db.commit()
    db.refresh(new_workspace_members)
    workspace_members_inserted_record = new_workspace_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "workspace_members_inserted_record": workspace_members_inserted_record
        },
    }
    return res


async def put_workspace_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkspaceMembersId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    invited_by_user_id: Union[int, float] = raw_data.invited_by_user_id
    accepted_at_dt: str = convert_to_datetime(raw_data.accepted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WorkspaceMembers)
    query = query.filter(and_(models.WorkspaceMembers.id == id))
    workspace_members_edited_record = query.first()

    if workspace_members_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "accepted_at_dt": accepted_at_dt,
            "invited_by_user_id": invited_by_user_id,
        }.items():
            setattr(workspace_members_edited_record, key, value)

        db.commit()

        db.refresh(workspace_members_edited_record)

        workspace_members_edited_record = (
            workspace_members_edited_record.to_dict()
            if hasattr(workspace_members_edited_record, "to_dict")
            else vars(workspace_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_members_edited_record": workspace_members_edited_record},
    }
    return res


async def delete_workspace_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkspaceMembers)
    query = query.filter(and_(models.WorkspaceMembers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        workspace_members_deleted = record_to_delete.to_dict()
    else:
        workspace_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_members_deleted": workspace_members_deleted},
    }
    return res


async def post_workspace_invitations(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkspaceInvitations,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    email: str = raw_data.email
    role: str = raw_data.role
    invited_by_user_id: Union[int, float] = raw_data.invited_by_user_id
    token: str = raw_data.token
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    accepted_at_dt: str = convert_to_datetime(raw_data.accepted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "email": email,
        "token": token,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "accepted_at_dt": accepted_at_dt,
        "invited_by_user_id": invited_by_user_id,
    }
    new_workspace_invitations = models.WorkspaceInvitations(**record_to_be_added)
    db.add(new_workspace_invitations)
    db.commit()
    db.refresh(new_workspace_invitations)
    workspace_invitations_inserted_record = new_workspace_invitations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "workspace_invitations_inserted_record": workspace_invitations_inserted_record
        },
    }
    return res


async def put_workspace_invitations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkspaceInvitationsId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    email: str = raw_data.email
    role: str = raw_data.role
    invited_by_user_id: Union[int, float] = raw_data.invited_by_user_id
    token: str = raw_data.token
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    accepted_at_dt: str = convert_to_datetime(raw_data.accepted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WorkspaceInvitations)
    query = query.filter(and_(models.WorkspaceInvitations.id == id))
    workspace_invitations_edited_record = query.first()

    if workspace_invitations_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "email": email,
            "token": token,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "accepted_at_dt": accepted_at_dt,
            "invited_by_user_id": invited_by_user_id,
        }.items():
            setattr(workspace_invitations_edited_record, key, value)

        db.commit()

        db.refresh(workspace_invitations_edited_record)

        workspace_invitations_edited_record = (
            workspace_invitations_edited_record.to_dict()
            if hasattr(workspace_invitations_edited_record, "to_dict")
            else vars(workspace_invitations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "workspace_invitations_edited_record": workspace_invitations_edited_record
        },
    }
    return res


async def delete_workspace_invitations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkspaceInvitations)
    query = query.filter(and_(models.WorkspaceInvitations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        workspace_invitations_deleted = record_to_delete.to_dict()
    else:
        workspace_invitations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_invitations_deleted": workspace_invitations_deleted},
    }
    return res


async def get_workspace_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkspaceSettings)
    query = query.filter(and_(models.WorkspaceSettings.id == id))

    workspace_settings_one = query.first()

    workspace_settings_one = (
        (
            workspace_settings_one.to_dict()
            if hasattr(workspace_settings_one, "to_dict")
            else vars(workspace_settings_one)
        )
        if workspace_settings_one
        else workspace_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_settings_one": workspace_settings_one},
    }
    return res


async def post_workspace_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkspaceSettings,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    default_agent_type: str = raw_data.default_agent_type
    auto_capture_leads: Union[int, float] = raw_data.auto_capture_leads
    chatbot_welcome_message: str = raw_data.chatbot_welcome_message
    chatbot_primary_color: str = raw_data.chatbot_primary_color
    timezone: str = raw_data.timezone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "timezone": timezone,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "auto_capture_leads": auto_capture_leads,
        "default_agent_type": default_agent_type,
        "chatbot_primary_color": chatbot_primary_color,
        "chatbot_welcome_message": chatbot_welcome_message,
    }
    new_workspace_settings = models.WorkspaceSettings(**record_to_be_added)
    db.add(new_workspace_settings)
    db.commit()
    db.refresh(new_workspace_settings)
    workspace_settings_inserted_record = new_workspace_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "workspace_settings_inserted_record": workspace_settings_inserted_record
        },
    }
    return res


async def put_workspace_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkspaceSettingsId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    default_agent_type: str = raw_data.default_agent_type
    auto_capture_leads: Union[int, float] = raw_data.auto_capture_leads
    chatbot_welcome_message: str = raw_data.chatbot_welcome_message
    chatbot_primary_color: str = raw_data.chatbot_primary_color
    timezone: str = raw_data.timezone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.WorkspaceSettings)
    query = query.filter(and_(models.WorkspaceSettings.id == id))
    workspace_settings_edited_record = query.first()

    if workspace_settings_edited_record:
        for key, value in {
            "id": id,
            "timezone": timezone,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "auto_capture_leads": auto_capture_leads,
            "default_agent_type": default_agent_type,
            "chatbot_primary_color": chatbot_primary_color,
            "chatbot_welcome_message": chatbot_welcome_message,
        }.items():
            setattr(workspace_settings_edited_record, key, value)

        db.commit()

        db.refresh(workspace_settings_edited_record)

        workspace_settings_edited_record = (
            workspace_settings_edited_record.to_dict()
            if hasattr(workspace_settings_edited_record, "to_dict")
            else vars(workspace_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_settings_edited_record": workspace_settings_edited_record},
    }
    return res


async def delete_workspace_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkspaceSettings)
    query = query.filter(and_(models.WorkspaceSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        workspace_settings_deleted = record_to_delete.to_dict()
    else:
        workspace_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_settings_deleted": workspace_settings_deleted},
    }
    return res


async def post_workspaces(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkspaces,
):
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    slug: str = raw_data.slug
    industry: str = raw_data.industry
    logo_url: str = raw_data.logo_url
    plan: str = raw_data.plan
    ai_model_provider: str = raw_data.ai_model_provider
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "plan": plan,
        "slug": slug,
        "industry": industry,
        "logo_url": logo_url,
        "owner_id": owner_id,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "ai_model_provider": ai_model_provider,
    }
    new_workspaces = models.Workspaces(**record_to_be_added)
    db.add(new_workspaces)
    db.commit()
    db.refresh(new_workspaces)
    workspaces_inserted_record = new_workspaces.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspaces_inserted_record": workspaces_inserted_record},
    }
    return res


async def put_workspaces_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkspacesId,
):
    id: str = raw_data.id
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    slug: str = raw_data.slug
    industry: str = raw_data.industry
    logo_url: str = raw_data.logo_url
    plan: str = raw_data.plan
    ai_model_provider: str = raw_data.ai_model_provider
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Workspaces)
    query = query.filter(and_(models.Workspaces.id == id))
    workspaces_edited_record = query.first()

    if workspaces_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "plan": plan,
            "slug": slug,
            "industry": industry,
            "logo_url": logo_url,
            "owner_id": owner_id,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "ai_model_provider": ai_model_provider,
        }.items():
            setattr(workspaces_edited_record, key, value)

        db.commit()

        db.refresh(workspaces_edited_record)

        workspaces_edited_record = (
            workspaces_edited_record.to_dict()
            if hasattr(workspaces_edited_record, "to_dict")
            else vars(workspaces_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspaces_edited_record": workspaces_edited_record},
    }
    return res


async def delete_workspaces_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Workspaces)
    query = query.filter(and_(models.Workspaces.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        workspaces_deleted = record_to_delete.to_dict()
    else:
        workspaces_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspaces_deleted": workspaces_deleted},
    }
    return res


async def get_workspace_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.WorkspaceSubscriptions)

    workspace_subscriptions_all = query.all()
    workspace_subscriptions_all = (
        [new_data.to_dict() for new_data in workspace_subscriptions_all]
        if workspace_subscriptions_all
        else workspace_subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_subscriptions_all": workspace_subscriptions_all},
    }
    return res


async def get_workspace_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkspaceSubscriptions)
    query = query.filter(and_(models.WorkspaceSubscriptions.id == id))

    workspace_subscriptions_one = query.first()

    workspace_subscriptions_one = (
        (
            workspace_subscriptions_one.to_dict()
            if hasattr(workspace_subscriptions_one, "to_dict")
            else vars(workspace_subscriptions_one)
        )
        if workspace_subscriptions_one
        else workspace_subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_subscriptions_one": workspace_subscriptions_one},
    }
    return res


async def post_workspace_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkspaceSubscriptions,
):
    workspace_id: Union[int, float] = raw_data.workspace_id
    plan_id: Union[int, float] = raw_data.plan_id
    billing_cycle: str = raw_data.billing_cycle
    subscription_status: str = raw_data.subscription_status
    stripe_subscription_id: str = raw_data.stripe_subscription_id
    stripe_customer_id: str = raw_data.stripe_customer_id
    current_period_start_dt: str = convert_to_datetime(raw_data.current_period_start_dt)
    current_period_end_dt: str = convert_to_datetime(raw_data.current_period_end_dt)
    cancelled_at_dt: str = convert_to_datetime(raw_data.cancelled_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "plan_id": plan_id,
        "workspace_id": workspace_id,
        "billing_cycle": billing_cycle,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cancelled_at_dt": cancelled_at_dt,
        "stripe_customer_id": stripe_customer_id,
        "subscription_status": subscription_status,
        "current_period_end_dt": current_period_end_dt,
        "stripe_subscription_id": stripe_subscription_id,
        "current_period_start_dt": current_period_start_dt,
    }
    new_workspace_subscriptions = models.WorkspaceSubscriptions(**record_to_be_added)
    db.add(new_workspace_subscriptions)
    db.commit()
    db.refresh(new_workspace_subscriptions)
    workspace_subscriptions_inserted_record = new_workspace_subscriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "workspace_subscriptions_inserted_record": workspace_subscriptions_inserted_record
        },
    }
    return res


async def put_workspace_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkspaceSubscriptionsId,
):
    id: str = raw_data.id
    workspace_id: Union[int, float] = raw_data.workspace_id
    plan_id: Union[int, float] = raw_data.plan_id
    billing_cycle: str = raw_data.billing_cycle
    subscription_status: str = raw_data.subscription_status
    stripe_subscription_id: str = raw_data.stripe_subscription_id
    stripe_customer_id: str = raw_data.stripe_customer_id
    current_period_start_dt: str = convert_to_datetime(raw_data.current_period_start_dt)
    current_period_end_dt: str = convert_to_datetime(raw_data.current_period_end_dt)
    cancelled_at_dt: str = convert_to_datetime(raw_data.cancelled_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.WorkspaceSubscriptions)
    query = query.filter(and_(models.WorkspaceSubscriptions.id == id))
    workspace_subscriptions_edited_record = query.first()

    if workspace_subscriptions_edited_record:
        for key, value in {
            "id": id,
            "plan_id": plan_id,
            "workspace_id": workspace_id,
            "billing_cycle": billing_cycle,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cancelled_at_dt": cancelled_at_dt,
            "stripe_customer_id": stripe_customer_id,
            "subscription_status": subscription_status,
            "current_period_end_dt": current_period_end_dt,
            "stripe_subscription_id": stripe_subscription_id,
            "current_period_start_dt": current_period_start_dt,
        }.items():
            setattr(workspace_subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(workspace_subscriptions_edited_record)

        workspace_subscriptions_edited_record = (
            workspace_subscriptions_edited_record.to_dict()
            if hasattr(workspace_subscriptions_edited_record, "to_dict")
            else vars(workspace_subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "workspace_subscriptions_edited_record": workspace_subscriptions_edited_record
        },
    }
    return res


async def delete_workspace_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkspaceSubscriptions)
    query = query.filter(and_(models.WorkspaceSubscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        workspace_subscriptions_deleted = record_to_delete.to_dict()
    else:
        workspace_subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspace_subscriptions_deleted": workspace_subscriptions_deleted},
    }
    return res

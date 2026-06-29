from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AgentConfigs(BaseModel):
    agent_id: int
    temperature: Optional[float]=None
    max_tokens: Optional[Union[int, float]]=None
    top_p: Optional[float]=None
    response_format: Optional[str]=None
    enable_citations: Optional[Union[int, float]]=None
    citation_count: Optional[Union[int, float]]=None
    fallback_response: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAgentConfigs(BaseModel):
    agent_id: int
    temperature: Optional[float]=None
    max_tokens: Optional[Union[int, float]]=None
    top_p: Optional[float]=None
    response_format: Optional[str]=None
    enable_citations: Optional[Union[int, float]]=None
    citation_count: Optional[Union[int, float]]=None
    fallback_response: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Agents(BaseModel):
    workspace_id: int
    agent_name: str
    agent_type: str
    model_provider: Optional[str]=None
    model_name: Optional[str]=None
    system_prompt: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    is_public: Optional[Union[int, float]]=None
    embed_token: str
    message_count: Optional[Union[int, float]]=None
    configuration_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAgents(BaseModel):
    workspace_id: int
    agent_name: str
    agent_type: str
    model_provider: Optional[str]=None
    model_name: Optional[str]=None
    system_prompt: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    is_public: Optional[Union[int, float]]=None
    embed_token: str
    message_count: Optional[Union[int, float]]=None
    configuration_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AnalyticsEvents(BaseModel):
    workspace_id: int
    event_type: str
    event_category: str
    event_data_json: Optional[str]=None
    agent_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    occurred_at_dt: Optional[Any]=None


class ReadAnalyticsEvents(BaseModel):
    workspace_id: int
    event_type: str
    event_category: str
    event_data_json: Optional[str]=None
    agent_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    occurred_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatMessages(BaseModel):
    agent_id: int
    workspace_id: int
    session_token: Optional[str]=None
    visitor_identifier: Optional[str]=None
    message_role: str
    message_content: str
    response_content: Optional[str]=None
    cited_chunk_ids: Optional[str]=None
    token_usage: Optional[Union[int, float]]=None
    response_time_ms: Optional[Union[int, float]]=None
    is_from_lead_capture: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    agent_id: int
    workspace_id: int
    session_token: Optional[str]=None
    visitor_identifier: Optional[str]=None
    message_role: str
    message_content: str
    response_content: Optional[str]=None
    cited_chunk_ids: Optional[str]=None
    token_usage: Optional[Union[int, float]]=None
    response_time_ms: Optional[Union[int, float]]=None
    is_from_lead_capture: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatSessions(BaseModel):
    agent_id: int
    workspace_id: int
    visitor_identifier: Optional[str]=None
    visitor_ip_address: Optional[str]=None
    visitor_user_agent: Optional[str]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    message_count: Optional[Union[int, float]]=None
    is_converted_to_lead: Optional[Union[int, float]]=None


class ReadChatSessions(BaseModel):
    agent_id: int
    workspace_id: int
    visitor_identifier: Optional[str]=None
    visitor_ip_address: Optional[str]=None
    visitor_user_agent: Optional[str]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    message_count: Optional[Union[int, float]]=None
    is_converted_to_lead: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class ContentItems(BaseModel):
    workspace_id: int
    content_type: str
    template_id: Optional[Union[int, float]]=None
    item_title: str
    prompt_inputs_json: Optional[str]=None
    generated_content: str
    tone_used: Optional[str]=None
    target_audience: Optional[str]=None
    keywords: Optional[str]=None
    status: Optional[str]=None
    word_count: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadContentItems(BaseModel):
    workspace_id: int
    content_type: str
    template_id: Optional[Union[int, float]]=None
    item_title: str
    prompt_inputs_json: Optional[str]=None
    generated_content: str
    tone_used: Optional[str]=None
    target_audience: Optional[str]=None
    keywords: Optional[str]=None
    status: Optional[str]=None
    word_count: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ContentTemplates(BaseModel):
    template_name: str
    content_type: str
    description: Optional[str]=None
    prompt_template: str
    input_fields_json: str
    default_tone: Optional[str]=None
    default_audience: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadContentTemplates(BaseModel):
    template_name: str
    content_type: str
    description: Optional[str]=None
    prompt_template: str
    input_fields_json: str
    default_tone: Optional[str]=None
    default_audience: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ContentVariants(BaseModel):
    content_item_id: int
    variant_index: int
    variant_content: str
    is_selected: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadContentVariants(BaseModel):
    content_item_id: int
    variant_index: int
    variant_content: str
    is_selected: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CrmContactNotes(BaseModel):
    contact_id: int
    workspace_id: int
    author_user_id: int
    note_content: str
    note_type: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCrmContactNotes(BaseModel):
    contact_id: int
    workspace_id: int
    author_user_id: int
    note_content: str
    note_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CrmContacts(BaseModel):
    workspace_id: int
    source_agent_id: Optional[Union[int, float]]=None
    contact_type: str
    full_name: str
    email_address: str
    phone_number: Optional[str]=None
    company_name: Optional[str]=None
    job_title: Optional[str]=None
    contact_status: Optional[str]=None
    lead_source: Optional[str]=None
    lead_score: Optional[Union[int, float]]=None
    assigned_to_user_id: Optional[Union[int, float]]=None
    last_interaction_at_dt: Optional[Any]=None
    converted_to_customer_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCrmContacts(BaseModel):
    workspace_id: int
    source_agent_id: Optional[Union[int, float]]=None
    contact_type: str
    full_name: str
    email_address: str
    phone_number: Optional[str]=None
    company_name: Optional[str]=None
    job_title: Optional[str]=None
    contact_status: Optional[str]=None
    lead_source: Optional[str]=None
    lead_score: Optional[Union[int, float]]=None
    assigned_to_user_id: Optional[Union[int, float]]=None
    last_interaction_at_dt: Optional[Any]=None
    converted_to_customer_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CrmTickets(BaseModel):
    workspace_id: int
    contact_id: Optional[Union[int, float]]=None
    source_agent_id: Optional[Union[int, float]]=None
    assigned_to_user_id: Optional[Union[int, float]]=None
    ticket_subject: str
    ticket_description: Optional[str]=None
    ticket_status: Optional[str]=None
    ticket_priority: Optional[str]=None
    ticket_category: Optional[str]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCrmTickets(BaseModel):
    workspace_id: int
    contact_id: Optional[Union[int, float]]=None
    source_agent_id: Optional[Union[int, float]]=None
    assigned_to_user_id: Optional[Union[int, float]]=None
    ticket_subject: str
    ticket_description: Optional[str]=None
    ticket_status: Optional[str]=None
    ticket_priority: Optional[str]=None
    ticket_category: Optional[str]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class KnowledgeChunks(BaseModel):
    knowledge_source_id: int
    workspace_id: int
    chunk_text: str
    chunk_index: int
    source_page: Optional[Union[int, float]]=None
    source_section: Optional[str]=None
    embedding_vector_id: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadKnowledgeChunks(BaseModel):
    knowledge_source_id: int
    workspace_id: int
    chunk_text: str
    chunk_index: int
    source_page: Optional[Union[int, float]]=None
    source_section: Optional[str]=None
    embedding_vector_id: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class KnowledgeSources(BaseModel):
    workspace_id: int
    source_type: str
    source_name: str
    file_url: Optional[str]=None
    crawl_url: Optional[str]=None
    status: str
    chunk_count: Optional[Union[int, float]]=None
    file_size_bytes: Optional[Union[int, float]]=None
    mime_type: Optional[str]=None
    processing_error: Optional[str]=None
    processed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadKnowledgeSources(BaseModel):
    workspace_id: int
    source_type: str
    source_name: str
    file_url: Optional[str]=None
    crawl_url: Optional[str]=None
    status: str
    chunk_count: Optional[Union[int, float]]=None
    file_size_bytes: Optional[Union[int, float]]=None
    mime_type: Optional[str]=None
    processing_error: Optional[str]=None
    processed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SubscriptionPlans(BaseModel):
    plan_name: str
    display_name: str
    monthly_price_cents: int
    yearly_price_cents: Optional[Union[int, float]]=None
    max_agents: Optional[Union[int, float]]=None
    max_knowledge_sources: Optional[Union[int, float]]=None
    max_messages_per_month: Optional[Union[int, float]]=None
    max_content_generations_per_month: Optional[Union[int, float]]=None
    max_team_members: Optional[Union[int, float]]=None
    features_json: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSubscriptionPlans(BaseModel):
    plan_name: str
    display_name: str
    monthly_price_cents: int
    yearly_price_cents: Optional[Union[int, float]]=None
    max_agents: Optional[Union[int, float]]=None
    max_knowledge_sources: Optional[Union[int, float]]=None
    max_messages_per_month: Optional[Union[int, float]]=None
    max_content_generations_per_month: Optional[Union[int, float]]=None
    max_team_members: Optional[Union[int, float]]=None
    features_json: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TicketMessages(BaseModel):
    ticket_id: int
    author_user_id: Optional[Union[int, float]]=None
    author_type: str
    message_content: str
    is_internal: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadTicketMessages(BaseModel):
    ticket_id: int
    author_user_id: Optional[Union[int, float]]=None
    author_type: str
    message_content: str
    is_internal: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UsageRecords(BaseModel):
    workspace_id: int
    usage_type: str
    usage_count: int
    usage_limit: int
    billing_period_start_dt: Any
    billing_period_end_dt: Any
    reset_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadUsageRecords(BaseModel):
    workspace_id: int
    usage_type: str
    usage_count: int
    usage_limit: int
    billing_period_start_dt: Any
    billing_period_end_dt: Any
    reset_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    phone_number: Optional[str]=None
    timezone: Optional[str]=None
    email_notifications_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    phone_number: Optional[str]=None
    timezone: Optional[str]=None
    email_notifications_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WebhookConfigs(BaseModel):
    workspace_id: int
    webhook_name: str
    webhook_url: str
    trigger_events: str
    secret_token: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_triggered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadWebhookConfigs(BaseModel):
    workspace_id: int
    webhook_name: str
    webhook_url: str
    trigger_events: str
    secret_token: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_triggered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WorkspaceApiKeys(BaseModel):
    workspace_id: int
    provider_name: str
    encrypted_key_value: str
    key_label: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_used_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadWorkspaceApiKeys(BaseModel):
    workspace_id: int
    provider_name: str
    encrypted_key_value: str
    key_label: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_used_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WorkspaceInvitations(BaseModel):
    workspace_id: int
    email: str
    role: str
    invited_by_user_id: Optional[Union[int, float]]=None
    token: str
    expires_at_dt: Any
    accepted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadWorkspaceInvitations(BaseModel):
    workspace_id: int
    email: str
    role: str
    invited_by_user_id: Optional[Union[int, float]]=None
    token: str
    expires_at_dt: Any
    accepted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WorkspaceMembers(BaseModel):
    workspace_id: int
    user_id: int
    role: str
    invited_by_user_id: Optional[Union[int, float]]=None
    accepted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadWorkspaceMembers(BaseModel):
    workspace_id: int
    user_id: int
    role: str
    invited_by_user_id: Optional[Union[int, float]]=None
    accepted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WorkspaceSettings(BaseModel):
    workspace_id: int
    default_agent_type: Optional[str]=None
    auto_capture_leads: Optional[Union[int, float]]=None
    chatbot_welcome_message: Optional[str]=None
    chatbot_primary_color: Optional[str]=None
    timezone: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadWorkspaceSettings(BaseModel):
    workspace_id: int
    default_agent_type: Optional[str]=None
    auto_capture_leads: Optional[Union[int, float]]=None
    chatbot_welcome_message: Optional[str]=None
    chatbot_primary_color: Optional[str]=None
    timezone: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WorkspaceSubscriptions(BaseModel):
    workspace_id: int
    plan_id: int
    billing_cycle: Optional[str]=None
    subscription_status: Optional[str]=None
    stripe_subscription_id: Optional[str]=None
    stripe_customer_id: Optional[str]=None
    current_period_start_dt: Optional[Any]=None
    current_period_end_dt: Optional[Any]=None
    cancelled_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadWorkspaceSubscriptions(BaseModel):
    workspace_id: int
    plan_id: int
    billing_cycle: Optional[str]=None
    subscription_status: Optional[str]=None
    stripe_subscription_id: Optional[str]=None
    stripe_customer_id: Optional[str]=None
    current_period_start_dt: Optional[Any]=None
    current_period_end_dt: Optional[Any]=None
    cancelled_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Workspaces(BaseModel):
    owner_id: int
    name: str
    slug: str
    industry: Optional[str]=None
    logo_url: Optional[str]=None
    plan: str
    ai_model_provider: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadWorkspaces(BaseModel):
    owner_id: int
    name: str
    slug: str
    industry: Optional[str]=None
    logo_url: Optional[str]=None
    plan: str
    ai_model_provider: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostChatMessages(BaseModel):
    agent_id: Union[int, float] = Field(...)
    workspace_id: Union[int, float] = Field(...)
    session_token: Optional[str]=None
    visitor_identifier: Optional[str]=None
    message_role: str = Field(..., max_length=20)
    message_content: str = Field(..., max_length=100)
    response_content: Optional[str]=None
    cited_chunk_ids: Optional[str]=None
    token_usage: Optional[Union[int, float]]=None
    response_time_ms: Optional[Union[int, float]]=None
    is_from_lead_capture: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    agent_id: Union[int, float] = Field(...)
    workspace_id: Union[int, float] = Field(...)
    session_token: Optional[str]=None
    visitor_identifier: Optional[str]=None
    message_role: str = Field(..., max_length=20)
    message_content: str = Field(..., max_length=100)
    response_content: Optional[str]=None
    cited_chunk_ids: Optional[str]=None
    token_usage: Optional[Union[int, float]]=None
    response_time_ms: Optional[Union[int, float]]=None
    is_from_lead_capture: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCrmContactNotes(BaseModel):
    contact_id: Union[int, float] = Field(...)
    workspace_id: Union[int, float] = Field(...)
    author_user_id: Union[int, float] = Field(...)
    note_content: str = Field(..., max_length=100)
    note_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCrmContactNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    contact_id: Union[int, float] = Field(...)
    workspace_id: Union[int, float] = Field(...)
    author_user_id: Union[int, float] = Field(...)
    note_content: str = Field(..., max_length=100)
    note_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    phone_number: Optional[str]=None
    timezone: Optional[str]=None
    email_notifications_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    phone_number: Optional[str]=None
    timezone: Optional[str]=None
    email_notifications_enabled: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWebhookConfigs(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    webhook_name: str = Field(..., max_length=255)
    webhook_url: str = Field(..., max_length=500)
    trigger_events: str = Field(..., max_length=100)
    secret_token: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_triggered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWebhookConfigsId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    webhook_name: str = Field(..., max_length=255)
    webhook_url: str = Field(..., max_length=500)
    trigger_events: str = Field(..., max_length=100)
    secret_token: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_triggered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContentTemplates(BaseModel):
    template_name: str = Field(..., max_length=255)
    content_type: str = Field(..., max_length=50)
    description: Optional[str]=None
    prompt_template: str = Field(..., max_length=100)
    input_fields_json: str = Field(..., max_length=100)
    default_tone: Optional[str]=None
    default_audience: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAnalyticsEvents(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=100)
    event_category: str = Field(..., max_length=50)
    event_data_json: Optional[str]=None
    agent_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    occurred_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAnalyticsEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=100)
    event_category: str = Field(..., max_length=50)
    event_data_json: Optional[str]=None
    agent_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    session_id: Optional[str]=None
    occurred_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContentItems(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    content_type: str = Field(..., max_length=50)
    template_id: Optional[Union[int, float]]=None
    item_title: str = Field(..., max_length=255)
    prompt_inputs_json: Optional[str]=None
    generated_content: str = Field(..., max_length=100)
    tone_used: Optional[str]=None
    target_audience: Optional[str]=None
    keywords: Optional[str]=None
    status: Optional[str]=None
    word_count: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContentItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    content_type: str = Field(..., max_length=50)
    template_id: Optional[Union[int, float]]=None
    item_title: str = Field(..., max_length=255)
    prompt_inputs_json: Optional[str]=None
    generated_content: str = Field(..., max_length=100)
    tone_used: Optional[str]=None
    target_audience: Optional[str]=None
    keywords: Optional[str]=None
    status: Optional[str]=None
    word_count: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCrmContacts(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    source_agent_id: Optional[Union[int, float]]=None
    contact_type: str = Field(..., max_length=50)
    full_name: str = Field(..., max_length=255)
    email_address: str = Field(..., max_length=255)
    phone_number: Optional[str]=None
    company_name: Optional[str]=None
    job_title: Optional[str]=None
    contact_status: Optional[str]=None
    lead_source: Optional[str]=None
    lead_score: Optional[Union[int, float]]=None
    assigned_to_user_id: Optional[Union[int, float]]=None
    last_interaction_at_dt: Optional[str]=None
    converted_to_customer_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCrmContactsId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    source_agent_id: Optional[Union[int, float]]=None
    contact_type: str = Field(..., max_length=50)
    full_name: str = Field(..., max_length=255)
    email_address: str = Field(..., max_length=255)
    phone_number: Optional[str]=None
    company_name: Optional[str]=None
    job_title: Optional[str]=None
    contact_status: Optional[str]=None
    lead_source: Optional[str]=None
    lead_score: Optional[Union[int, float]]=None
    assigned_to_user_id: Optional[Union[int, float]]=None
    last_interaction_at_dt: Optional[str]=None
    converted_to_customer_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContentTemplatesId(BaseModel):
    id: str = Field(..., max_length=100)
    template_name: str = Field(..., max_length=255)
    content_type: str = Field(..., max_length=50)
    description: Optional[str]=None
    prompt_template: str = Field(..., max_length=100)
    input_fields_json: str = Field(..., max_length=100)
    default_tone: Optional[str]=None
    default_audience: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubscriptionPlans(BaseModel):
    plan_name: str = Field(..., max_length=50)
    display_name: str = Field(..., max_length=100)
    monthly_price_cents: Union[int, float] = Field(...)
    yearly_price_cents: Optional[Union[int, float]]=None
    max_agents: Optional[Union[int, float]]=None
    max_knowledge_sources: Optional[Union[int, float]]=None
    max_messages_per_month: Optional[Union[int, float]]=None
    max_content_generations_per_month: Optional[Union[int, float]]=None
    max_team_members: Optional[Union[int, float]]=None
    features_json: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionPlansId(BaseModel):
    id: str = Field(..., max_length=100)
    plan_name: str = Field(..., max_length=50)
    display_name: str = Field(..., max_length=100)
    monthly_price_cents: Union[int, float] = Field(...)
    yearly_price_cents: Optional[Union[int, float]]=None
    max_agents: Optional[Union[int, float]]=None
    max_knowledge_sources: Optional[Union[int, float]]=None
    max_messages_per_month: Optional[Union[int, float]]=None
    max_content_generations_per_month: Optional[Union[int, float]]=None
    max_team_members: Optional[Union[int, float]]=None
    features_json: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAgents(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    agent_name: str = Field(..., max_length=255)
    agent_type: str = Field(..., max_length=50)
    model_provider: Optional[str]=None
    model_name: Optional[str]=None
    system_prompt: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    is_public: Optional[Union[int, float]]=None
    embed_token: str = Field(..., max_length=255)
    message_count: Optional[Union[int, float]]=None
    configuration_json: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAgentsId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    agent_name: str = Field(..., max_length=255)
    agent_type: str = Field(..., max_length=50)
    model_provider: Optional[str]=None
    model_name: Optional[str]=None
    system_prompt: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    is_public: Optional[Union[int, float]]=None
    embed_token: str = Field(..., max_length=255)
    message_count: Optional[Union[int, float]]=None
    configuration_json: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatSessions(BaseModel):
    agent_id: Union[int, float] = Field(...)
    workspace_id: Union[int, float] = Field(...)
    visitor_identifier: Optional[str]=None
    visitor_ip_address: Optional[str]=None
    visitor_user_agent: Optional[str]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    message_count: Optional[Union[int, float]]=None
    is_converted_to_lead: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostUsageRecords(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    usage_type: str = Field(..., max_length=50)
    usage_count: Union[int, float] = Field(...)
    usage_limit: Union[int, float] = Field(...)
    billing_period_start_dt: str = Field(..., max_length=100)
    billing_period_end_dt: str = Field(..., max_length=100)
    reset_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsageRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    usage_type: str = Field(..., max_length=50)
    usage_count: Union[int, float] = Field(...)
    usage_limit: Union[int, float] = Field(...)
    billing_period_start_dt: str = Field(..., max_length=100)
    billing_period_end_dt: str = Field(..., max_length=100)
    reset_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCrmTickets(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    contact_id: Optional[Union[int, float]]=None
    source_agent_id: Optional[Union[int, float]]=None
    assigned_to_user_id: Optional[Union[int, float]]=None
    ticket_subject: str = Field(..., max_length=500)
    ticket_description: Optional[str]=None
    ticket_status: Optional[str]=None
    ticket_priority: Optional[str]=None
    ticket_category: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCrmTicketsId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    contact_id: Optional[Union[int, float]]=None
    source_agent_id: Optional[Union[int, float]]=None
    assigned_to_user_id: Optional[Union[int, float]]=None
    ticket_subject: str = Field(..., max_length=500)
    ticket_description: Optional[str]=None
    ticket_status: Optional[str]=None
    ticket_priority: Optional[str]=None
    ticket_category: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTicketMessages(BaseModel):
    ticket_id: Union[int, float] = Field(...)
    author_user_id: Optional[Union[int, float]]=None
    author_type: str = Field(..., max_length=50)
    message_content: str = Field(..., max_length=100)
    is_internal: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTicketMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    ticket_id: Union[int, float] = Field(...)
    author_user_id: Optional[Union[int, float]]=None
    author_type: str = Field(..., max_length=50)
    message_content: str = Field(..., max_length=100)
    is_internal: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostKnowledgeChunks(BaseModel):
    knowledge_source_id: Union[int, float] = Field(...)
    workspace_id: Union[int, float] = Field(...)
    chunk_text: str = Field(..., max_length=100)
    chunk_index: Union[int, float] = Field(...)
    source_page: Optional[Union[int, float]]=None
    source_section: Optional[str]=None
    embedding_vector_id: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    agent_id: Union[int, float] = Field(...)
    workspace_id: Union[int, float] = Field(...)
    visitor_identifier: Optional[str]=None
    visitor_ip_address: Optional[str]=None
    visitor_user_agent: Optional[str]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    message_count: Optional[Union[int, float]]=None
    is_converted_to_lead: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostKnowledgeSources(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    source_type: str = Field(..., max_length=50)
    source_name: str = Field(..., max_length=255)
    file_url: Optional[str]=None
    crawl_url: Optional[str]=None
    status: str = Field(..., max_length=50)
    chunk_count: Optional[Union[int, float]]=None
    file_size_bytes: Optional[Union[int, float]]=None
    mime_type: Optional[str]=None
    processing_error: Optional[str]=None
    processed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutKnowledgeSourcesId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    source_type: str = Field(..., max_length=50)
    source_name: str = Field(..., max_length=255)
    file_url: Optional[str]=None
    crawl_url: Optional[str]=None
    status: str = Field(..., max_length=50)
    chunk_count: Optional[Union[int, float]]=None
    file_size_bytes: Optional[Union[int, float]]=None
    mime_type: Optional[str]=None
    processing_error: Optional[str]=None
    processed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutKnowledgeChunksId(BaseModel):
    id: str = Field(..., max_length=100)
    knowledge_source_id: Union[int, float] = Field(...)
    workspace_id: Union[int, float] = Field(...)
    chunk_text: str = Field(..., max_length=100)
    chunk_index: Union[int, float] = Field(...)
    source_page: Optional[Union[int, float]]=None
    source_section: Optional[str]=None
    embedding_vector_id: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWorkspaceApiKeys(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    provider_name: str = Field(..., max_length=50)
    encrypted_key_value: str = Field(..., max_length=100)
    key_label: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_used_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkspaceApiKeysId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    provider_name: str = Field(..., max_length=50)
    encrypted_key_value: str = Field(..., max_length=100)
    key_label: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_used_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAgentConfigs(BaseModel):
    agent_id: Union[int, float] = Field(...)
    temperature: Optional[Any]=None
    max_tokens: Optional[Union[int, float]]=None
    top_p: Optional[Any]=None
    response_format: Optional[str]=None
    enable_citations: Optional[Union[int, float]]=None
    citation_count: Optional[Union[int, float]]=None
    fallback_response: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAgentConfigsId(BaseModel):
    id: str = Field(..., max_length=100)
    agent_id: Union[int, float] = Field(...)
    temperature: Optional[Any]=None
    max_tokens: Optional[Union[int, float]]=None
    top_p: Optional[Any]=None
    response_format: Optional[str]=None
    enable_citations: Optional[Union[int, float]]=None
    citation_count: Optional[Union[int, float]]=None
    fallback_response: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContentVariants(BaseModel):
    content_item_id: Union[int, float] = Field(...)
    variant_index: Union[int, float] = Field(...)
    variant_content: str = Field(..., max_length=100)
    is_selected: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContentVariantsId(BaseModel):
    id: str = Field(..., max_length=100)
    content_item_id: Union[int, float] = Field(...)
    variant_index: Union[int, float] = Field(...)
    variant_content: str = Field(..., max_length=100)
    is_selected: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWorkspaceMembers(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=50)
    invited_by_user_id: Optional[Union[int, float]]=None
    accepted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkspaceMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=50)
    invited_by_user_id: Optional[Union[int, float]]=None
    accepted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWorkspaceInvitations(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    role: str = Field(..., max_length=50)
    invited_by_user_id: Optional[Union[int, float]]=None
    token: str = Field(..., max_length=255)
    expires_at_dt: str = Field(..., max_length=100)
    accepted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkspaceInvitationsId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    role: str = Field(..., max_length=50)
    invited_by_user_id: Optional[Union[int, float]]=None
    token: str = Field(..., max_length=255)
    expires_at_dt: str = Field(..., max_length=100)
    accepted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWorkspaceSettings(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    default_agent_type: Optional[str]=None
    auto_capture_leads: Optional[Union[int, float]]=None
    chatbot_welcome_message: Optional[str]=None
    chatbot_primary_color: Optional[str]=None
    timezone: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkspaceSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    default_agent_type: Optional[str]=None
    auto_capture_leads: Optional[Union[int, float]]=None
    chatbot_welcome_message: Optional[str]=None
    chatbot_primary_color: Optional[str]=None
    timezone: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWorkspaces(BaseModel):
    owner_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    industry: Optional[str]=None
    logo_url: Optional[str]=None
    plan: str = Field(..., max_length=50)
    ai_model_provider: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkspacesId(BaseModel):
    id: str = Field(..., max_length=100)
    owner_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    industry: Optional[str]=None
    logo_url: Optional[str]=None
    plan: str = Field(..., max_length=50)
    ai_model_provider: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWorkspaceSubscriptions(BaseModel):
    workspace_id: Union[int, float] = Field(...)
    plan_id: Union[int, float] = Field(...)
    billing_cycle: Optional[str]=None
    subscription_status: Optional[str]=None
    stripe_subscription_id: Optional[str]=None
    stripe_customer_id: Optional[str]=None
    current_period_start_dt: Optional[str]=None
    current_period_end_dt: Optional[str]=None
    cancelled_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkspaceSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    workspace_id: Union[int, float] = Field(...)
    plan_id: Union[int, float] = Field(...)
    billing_cycle: Optional[str]=None
    subscription_status: Optional[str]=None
    stripe_subscription_id: Optional[str]=None
    stripe_customer_id: Optional[str]=None
    current_period_start_dt: Optional[str]=None
    current_period_end_dt: Optional[str]=None
    cancelled_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCrmContactNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_crm_contact_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCrmContactNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_crm_contact_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWebhookConfigsIdQueryParams(BaseModel):
    """Query parameter validation for get_webhook_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAnalyticsEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_analytics_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAnalyticsEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_analytics_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContentItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_content_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContentItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_content_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWebhookConfigsIdQueryParams(BaseModel):
    """Query parameter validation for delete_webhook_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCrmContactsIdQueryParams(BaseModel):
    """Query parameter validation for get_crm_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCrmContactsIdQueryParams(BaseModel):
    """Query parameter validation for delete_crm_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContentTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for get_content_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContentTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_content_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAgentsIdQueryParams(BaseModel):
    """Query parameter validation for get_agents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubscriptionPlansIdQueryParams(BaseModel):
    """Query parameter validation for get_subscription_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionPlansIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscription_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAgentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_agents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsageRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_usage_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsageRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_usage_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCrmTicketsIdQueryParams(BaseModel):
    """Query parameter validation for get_crm_tickets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTicketMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_ticket_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTicketMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ticket_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetKnowledgeChunksIdQueryParams(BaseModel):
    """Query parameter validation for get_knowledge_chunks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetKnowledgeSourcesIdQueryParams(BaseModel):
    """Query parameter validation for get_knowledge_sources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorkspaceApiKeysIdQueryParams(BaseModel):
    """Query parameter validation for get_workspace_api_keys_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteKnowledgeSourcesIdQueryParams(BaseModel):
    """Query parameter validation for delete_knowledge_sources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteKnowledgeChunksIdQueryParams(BaseModel):
    """Query parameter validation for delete_knowledge_chunks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorkspaceInvitationsIdQueryParams(BaseModel):
    """Query parameter validation for get_workspace_invitations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkspaceApiKeysIdQueryParams(BaseModel):
    """Query parameter validation for delete_workspace_api_keys_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorkspacesIdQueryParams(BaseModel):
    """Query parameter validation for get_workspaces_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCrmTicketsIdQueryParams(BaseModel):
    """Query parameter validation for delete_crm_tickets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAgentConfigsIdQueryParams(BaseModel):
    """Query parameter validation for get_agent_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContentVariantsIdQueryParams(BaseModel):
    """Query parameter validation for get_content_variants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContentVariantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_content_variants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAgentConfigsIdQueryParams(BaseModel):
    """Query parameter validation for delete_agent_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorkspaceMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_workspace_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkspaceMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_workspace_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkspaceInvitationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_workspace_invitations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorkspaceSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_workspace_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkspaceSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_workspace_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkspacesIdQueryParams(BaseModel):
    """Query parameter validation for delete_workspaces_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorkspaceSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_workspace_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkspaceSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_workspace_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AgentConfigs(Base):
    __tablename__ = "agent_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_id = Column(Integer)
    temperature = Column(Float, nullable=True)
    max_tokens = Column(Integer, nullable=True)
    top_p = Column(Float, nullable=True)
    response_format = Column(String, nullable=True)
    enable_citations = Column(Integer, nullable=True)
    citation_count = Column(Integer, nullable=True)
    fallback_response = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Agents(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    agent_name = Column(String)
    agent_type = Column(String)
    model_provider = Column(String, nullable=True)
    model_name = Column(String, nullable=True)
    system_prompt = Column(String, nullable=True)
    is_live = Column(Integer, nullable=True)
    is_public = Column(Integer, nullable=True)
    embed_token = Column(String)
    message_count = Column(Integer, nullable=True)
    configuration_json = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AnalyticsEvents(Base):
    __tablename__ = "analytics_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    event_type = Column(String)
    event_category = Column(String)
    event_data_json = Column(String, nullable=True)
    agent_id = Column(Integer, nullable=True)
    user_id = Column(Integer, nullable=True)
    session_id = Column(String, nullable=True)
    occurred_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChatMessages(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_id = Column(Integer)
    workspace_id = Column(Integer)
    session_token = Column(String, nullable=True)
    visitor_identifier = Column(String, nullable=True)
    message_role = Column(String)
    message_content = Column(String)
    response_content = Column(String, nullable=True)
    cited_chunk_ids = Column(String, nullable=True)
    token_usage = Column(Integer, nullable=True)
    response_time_ms = Column(Integer, nullable=True)
    is_from_lead_capture = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChatSessions(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_id = Column(Integer)
    workspace_id = Column(Integer)
    visitor_identifier = Column(String, nullable=True)
    visitor_ip_address = Column(String, nullable=True)
    visitor_user_agent = Column(String, nullable=True)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    message_count = Column(Integer, nullable=True)
    is_converted_to_lead = Column(Integer, nullable=True)


class ContentItems(Base):
    __tablename__ = "content_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    content_type = Column(String)
    template_id = Column(Integer, nullable=True)
    item_title = Column(String)
    prompt_inputs_json = Column(String, nullable=True)
    generated_content = Column(String)
    tone_used = Column(String, nullable=True)
    target_audience = Column(String, nullable=True)
    keywords = Column(String, nullable=True)
    status = Column(String, nullable=True)
    word_count = Column(Integer, nullable=True)
    created_by_user_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ContentTemplates(Base):
    __tablename__ = "content_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    template_name = Column(String)
    content_type = Column(String)
    description = Column(String, nullable=True)
    prompt_template = Column(String)
    input_fields_json = Column(String)
    default_tone = Column(String, nullable=True)
    default_audience = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    usage_count = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ContentVariants(Base):
    __tablename__ = "content_variants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    content_item_id = Column(Integer)
    variant_index = Column(Integer)
    variant_content = Column(String)
    is_selected = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CrmContactNotes(Base):
    __tablename__ = "crm_contact_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    contact_id = Column(Integer)
    workspace_id = Column(Integer)
    author_user_id = Column(Integer)
    note_content = Column(String)
    note_type = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CrmContacts(Base):
    __tablename__ = "crm_contacts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    source_agent_id = Column(Integer, nullable=True)
    contact_type = Column(String)
    full_name = Column(String)
    email_address = Column(String)
    phone_number = Column(String, nullable=True)
    company_name = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    contact_status = Column(String, nullable=True)
    lead_source = Column(String, nullable=True)
    lead_score = Column(Integer, nullable=True)
    assigned_to_user_id = Column(Integer, nullable=True)
    last_interaction_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    converted_to_customer_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CrmTickets(Base):
    __tablename__ = "crm_tickets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    contact_id = Column(Integer, nullable=True)
    source_agent_id = Column(Integer, nullable=True)
    assigned_to_user_id = Column(Integer, nullable=True)
    ticket_subject = Column(String)
    ticket_description = Column(String, nullable=True)
    ticket_status = Column(String, nullable=True)
    ticket_priority = Column(String, nullable=True)
    ticket_category = Column(String, nullable=True)
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class KnowledgeChunks(Base):
    __tablename__ = "knowledge_chunks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    knowledge_source_id = Column(Integer)
    workspace_id = Column(Integer)
    chunk_text = Column(String)
    chunk_index = Column(Integer)
    source_page = Column(Integer, nullable=True)
    source_section = Column(String, nullable=True)
    embedding_vector_id = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class KnowledgeSources(Base):
    __tablename__ = "knowledge_sources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    source_type = Column(String)
    source_name = Column(String)
    file_url = Column(String, nullable=True)
    crawl_url = Column(String, nullable=True)
    status = Column(String)
    chunk_count = Column(Integer, nullable=True)
    file_size_bytes = Column(Integer, nullable=True)
    mime_type = Column(String, nullable=True)
    processing_error = Column(String, nullable=True)
    processed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SubscriptionPlans(Base):
    __tablename__ = "subscription_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_name = Column(String)
    display_name = Column(String)
    monthly_price_cents = Column(Integer)
    yearly_price_cents = Column(Integer, nullable=True)
    max_agents = Column(Integer, nullable=True)
    max_knowledge_sources = Column(Integer, nullable=True)
    max_messages_per_month = Column(Integer, nullable=True)
    max_content_generations_per_month = Column(Integer, nullable=True)
    max_team_members = Column(Integer, nullable=True)
    features_json = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TicketMessages(Base):
    __tablename__ = "ticket_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticket_id = Column(Integer)
    author_user_id = Column(Integer, nullable=True)
    author_type = Column(String)
    message_content = Column(String)
    is_internal = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UsageRecords(Base):
    __tablename__ = "usage_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    usage_type = Column(String)
    usage_count = Column(Integer)
    usage_limit = Column(Integer)
    billing_period_start_dt = Column(DateTime, server_default=text_sql("now()"))
    billing_period_end_dt = Column(DateTime, server_default=text_sql("now()"))
    reset_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)
    timezone = Column(String, nullable=True)
    email_notifications_enabled = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WebhookConfigs(Base):
    __tablename__ = "webhook_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    webhook_name = Column(String)
    webhook_url = Column(String)
    trigger_events = Column(String)
    secret_token = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    last_triggered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WorkspaceApiKeys(Base):
    __tablename__ = "workspace_api_keys"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    provider_name = Column(String)
    encrypted_key_value = Column(String)
    key_label = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    last_used_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WorkspaceInvitations(Base):
    __tablename__ = "workspace_invitations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    email = Column(String)
    role = Column(String)
    invited_by_user_id = Column(Integer, nullable=True)
    token = Column(String)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    accepted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WorkspaceMembers(Base):
    __tablename__ = "workspace_members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    user_id = Column(Integer)
    role = Column(String)
    invited_by_user_id = Column(Integer, nullable=True)
    accepted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WorkspaceSettings(Base):
    __tablename__ = "workspace_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    default_agent_type = Column(String, nullable=True)
    auto_capture_leads = Column(Integer, nullable=True)
    chatbot_welcome_message = Column(String, nullable=True)
    chatbot_primary_color = Column(String, nullable=True)
    timezone = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WorkspaceSubscriptions(Base):
    __tablename__ = "workspace_subscriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workspace_id = Column(Integer)
    plan_id = Column(Integer)
    billing_cycle = Column(String, nullable=True)
    subscription_status = Column(String, nullable=True)
    stripe_subscription_id = Column(String, nullable=True)
    stripe_customer_id = Column(String, nullable=True)
    current_period_start_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    current_period_end_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    cancelled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Workspaces(Base):
    __tablename__ = "workspaces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_id = Column(Integer)
    name = Column(String)
    slug = Column(String)
    industry = Column(String, nullable=True)
    logo_url = Column(String, nullable=True)
    plan = Column(String)
    ai_model_provider = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))



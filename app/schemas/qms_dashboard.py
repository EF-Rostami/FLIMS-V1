from pydantic import BaseModel, Field




# QMS_Dashboard Statistics
class DashboardStats(BaseModel):
    total_documents: int
    documents_for_review: int
    open_non_conformities: int
    active_audits: int
    pending_changes: int
    open_customer_feedback: int

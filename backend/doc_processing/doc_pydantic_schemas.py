from pydantic import BaseModel, field_validator, ConfigDict


class WorkflowMixin:
    """DRY"""

    id: int
    idempotency_key: int
    status: str


class WorkflowSchema(WorkflowMixin, BaseModel):
    model_config = ConfigDict(extra="forbid")
    @field_validator("status")
    @classmethod
    def must_be_in_list(cls, value):
        if value not in ["new", "processing", "processed", "declined"]:
            raise ValueError(f"PLease specify the correct status instead of: {value}")


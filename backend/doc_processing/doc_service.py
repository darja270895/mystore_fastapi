from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from doc_processing.doc_db_interface import DocWorkflowInterface
from .doc_pydantic_schemas import WorkflowSchema


class DocService:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.workflowinterface = DocWorkflowInterface(db_session)

    async def create(self, workflow_data):
        try:
            data = WorkflowSchema.model_validate(workflow_data)
            id = await self.workflowinterface.create_workflow(data)
            self.db_session.commit()
            self.db_session.refresh(id)
            return id

        # Bypass exception to higher level
        except ValueError as e:
            raise ValueError(e)
        except ValidationError as e:
            raise ValidationError(e)

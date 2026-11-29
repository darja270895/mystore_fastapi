from sqlalchemy.ext.asyncio import AsyncSession

from . import doc_models


class DocWorkflowInterface:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    def get_current_status(self):
        ...

    def get_full_data(self):
        ...

    def update_status(self):
        ...

    async def create_workflow(self, workflow_data):
        workflow = doc_models.Workflow(id=workflow_data.id, idempotency_key=workflow_data.idempotency_key, status='new')
        self.db_session.add(workflow)
        await self.db_session.flush() ##add to current transaction
        return workflow.id

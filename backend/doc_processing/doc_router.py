from fastapi import APIRouter, Depends, HTTPException

from dependencies import get_doc_service
from doc_processing.doc_pydantic_schemas import WorkflowSchema
from doc_processing.doc_service import DocService

router = APIRouter(
    prefix="/doc",
    tags=["Docs"]
)

@router.post("/")
async def create(workflow_data: WorkflowSchema, service: DocService = Depends(get_doc_service)):
    if len(workflow_data.model_fields_set) != 3:
        raise HTTPException(status_code=400, detail='Expected 3 parameters')
    workflow_id = await service.create(workflow_data=workflow_data)
    return {"id": workflow_id}

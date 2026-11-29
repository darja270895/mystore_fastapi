from sqlalchemy.orm import *
from sqlalchemy import *

from database import Base

class Workflow(Base):
    __tablename__ = "doc_workflow"

    id = mapped_column(Integer, primary_key=True, index=True)
    idempotency_key = mapped_column(Integer, index=True)
    status = mapped_column(String)
from typing import List, Optional
from pydantic import BaseModel, Field


class InvoiceCreate(BaseModel):
    customer: str = Field(..., min_length=2, max_length=100)
    amount: float = Field(..., gt=0)
    internal_note: str = Field(default="", max_length=250)


class InvoiceUpdate(BaseModel):
    customer: Optional[str] = Field(default=None, min_length=2, max_length=100)
    amount: Optional[float] = Field(default=None, gt=0)
    status: Optional[str] = Field(default=None, pattern="^(pending|paid|overdue|cancelled)$")
    internal_note: Optional[str] = Field(default=None, max_length=250)


class InvoiceResponse(BaseModel):
    id: int
    customer: str
    amount: float
    status: str

    class Config:
        from_attributes = True


class InvoiceListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    invoices: List[InvoiceResponse]
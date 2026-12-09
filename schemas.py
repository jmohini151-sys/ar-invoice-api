from typing import List, Optional
from pydantic import BaseModel, Field


class CustomerCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=120)


class CustomerResponse(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


class InvoiceCreate(BaseModel):
    customer_id: int = Field(..., gt=0)
    amount: float = Field(..., gt=0)
    internal_note: str = Field(default="", max_length=250)


class InvoiceUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0)
    status: Optional[str] = Field(default=None, pattern="^(pending|paid|overdue|cancelled)$")
    internal_note: Optional[str] = Field(default=None, max_length=250)


class InvoiceResponse(BaseModel):
    id: int
    customer_id: int
    amount: float
    status: str

    class Config:
        from_attributes = True


class InvoiceListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    invoices: List[InvoiceResponse]


# Nested schema: returns Customer + all their Invoices in one response
class CustomerWithInvoices(CustomerResponse):
    invoices: List[InvoiceResponse] = []
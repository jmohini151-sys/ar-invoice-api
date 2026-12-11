from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import date


class CustomerCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=120)


class CustomerResponse(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


class PaymentCreate(BaseModel):
    amount : float = Field(..., gt=0)
    payment_date : Optional[date] = None
    payment_method : str = Field(default='bank_transfer', pattern = '^(bank_transfer|card|cash|upi|cheque)$')
    reference_no : str = Field(default='', max_length=100)

class PaymentResponse(BaseModel):
    id : int
    invoice_id : int
    amount : float
    payment_date : date
    payment_method : str
    reference_no : str

    class Config:
        from_attributes = True


class InvoiceCreate(BaseModel):
    customer_id: int = Field(..., gt=0)
    amount: float = Field(..., gt=0)
    internal_note: str = Field(default="", max_length=250)
    due_date : Optional[date] = None


class InvoiceUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0)
    status: Optional[str] = Field(default=None, pattern="^(pending|paid|overdue|cancelled)$")
    internal_note: Optional[str] = Field(default=None, max_length=250)
    due_date : Optional[date] = None


class InvoiceResponse(BaseModel):
    id: int
    customer_id: int
    amount: float
    status: str
    due_date : Optional[date] = None
    owner : CustomerResponse
    payments : List[PaymentResponse] = []

    class Config:
        from_attributes = True


class InvoiceListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    invoices: List[InvoiceResponse]

class InvoiceSummary(BaseModel):
    id : int
    amount : float
    status : str
    due_date : Optional[date] = None

    class Config:
        from_attributes = True


# Nested schema: returns Customer + all their Invoices in one response
class CustomerWithInvoices(CustomerResponse):
    invoices: List[InvoiceResponse] = []

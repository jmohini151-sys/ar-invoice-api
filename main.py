from typing import Optional
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

import models
from database import engine, SessionLocal

models.Base.metadata.create_all(bind = engine)

app = FastAPI(title = 'Accounts Receivable API (SQLite + SQLAlchemy)')

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class InvoiceCreate(BaseModel):
    customer : str = Field(..., min_length=2, max_length=100)
    amount : float = Field(..., gt=0)
    internal_note : str = Field(default='', max_length=250)

class InvoiceResponse(BaseModel):
    id: int
    customer : str
    amount : float
    status : str

    class Config:
        from_attributes = True


@app.post('/invoices', response_model=InvoiceResponse, status_code = 201)
def create_invoice(payload: InvoiceCreate, db: Session = Depends(get_db)):
    new_invoice = models.Invoice(
        customer = payload.customer,
        amount = payload.amount,
        status = 'pending',
        internal_note = payload.internal_note
    )

    db.add(new_invoice)
    db.commit()
    db.refresh(new_invoice)
    return new_invoice

@app.get('/invoices')
def list_invoice(
    status : Optional[str] = None,
    min_amount : float = 0.0,
    db:Session = Depends(get_db),
):

    query = db.query(models.Invoice)
    if status is not None:
        query = query.filter(models.Invoice.status == status.lower())
    if min_amount > 0:
        query = query.filter(models.Invoice.amount >= min_amount)
    results = query.all()
    return {'count' : len(results), 'Invoices': results}


from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, Response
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

class InvoiceUpdate(BaseModel):
    customer :  Optional[str] = Field(default=None, min_length=2, max_length=250)
    amount : Optional[float] = Field(default = None, gt=0)
    status : Optional[str] = Field(default = None, pattern="^(pending|paid|overdue|cancelled)$")
    internal_note : Optional[str] = Field(default = None, max_length = 250)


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


@app.get('/invoices/{invoice_id}',response_model = InvoiceResponse)
def get_invoice(invoice_id:int, db: Session= Depends(get_db)):
    invoice = db.query(models.Invoice).filter(models.Invoice.id == invoice_id).first()

    if invoice is None:
        raise HTTPException(status_code=404,detail = 'Invoice Not Found')

    return invoice


@app.put('/invoices/{invoice_id}', response_model = InvoiceResponse)
def update_invoice(invoice_id: int, payload: InvoiceUpdate, db: Session = Depends(get_db)):
    invoice = db.query(models.Invoice).filter(models.Invoice.id == invoice_id).first()
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice Not Found")

    if payload.customer is not None:
        invoice.customer = payload.customer
    if payload.amount is not None:
        invoice.amount = payload.amount
    if payload.status is not None:
        invoice.status = payload.status
    if payload.internal_note is not None:
        invoice.internal_note = payload.internal_note

    db.commit()
    db.refresh(invoice)
    return invoice

@app.delete('/invoices/{invoice_id}',status_code=204)
def delete_invoice(invoice_id:int,db:Session = Depends(get_db)):
    invoice = db.query(models.Invoice).filter(models.Invoice.id == invoice_id).first()
    if invoice is None:
        raise HTTPException(status_code=404, detail = 'Invoice Not Found')

    if invoice.status == 'paid':
        raise HTTPException(status_code=400,detail='Can not delete paid Invoice')

    db.delete(invoice)
    db.commit()
    return Response(status_code = 204)
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import asc, desc
from sqlalchemy.orm import Session, joinedload, selectinload
from database import SessionLocal
from datetime import date

import models
import schemas

router = APIRouter(
    prefix="/invoices",
    tags=["Invoices"],
)

ALLOWED_SORT_FIELDS = {
    "id": models.Invoice.id,
    "amount": models.Invoice.amount,
    "customer_id": models.Invoice.customer_id,
    "status": models.Invoice.status,
}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=schemas.InvoiceResponse, status_code=201)
def create_invoice(payload: schemas.InvoiceCreate, db: Session = Depends(get_db)):
    customer = (
        db.query(models.Customer)
        .filter(models.Customer.id == payload.customer_id)
        .first()
    )
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    new_invoice = models.Invoice(
        customer_id=payload.customer_id,
        amount=payload.amount,
        status="pending",
        internal_note=payload.internal_note,
        due_date = payload.due_date
    )
    db.add(new_invoice)
    db.commit()
    db.refresh(new_invoice)
    return new_invoice


@router.get("", response_model=schemas.InvoiceListResponse)
def list_invoice(
    status: Optional[str] = None,
    min_amount: float = 0.0,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(default="id"),
    order: str = Query(default="asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    query = db.query(models.Invoice).options(joinedload(models.Invoice.owner), selectinload(models.Invoice.payments))

    if status is not None:
        query = query.filter(models.Invoice.status == status.lower())
    if min_amount > 0:
        query = query.filter(models.Invoice.amount >= min_amount)

    sort_column = ALLOWED_SORT_FIELDS.get(sort_by, models.Invoice.id)
    if order.lower() == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))

    total = query.count()
    results = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "invoices": results,
    }


@router.get("/{invoice_id}", response_model=schemas.InvoiceResponse)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    # invoice = db.query(models.Invoice).filter(models.Invoice.id == invoice_id).first()
    invoice = (
        db.query(models.Invoice)
        .options(joinedload(models.Invoice.owner), selectinload(models.Invoice.payments))
        .filter(models.Invoice.id == invoice_id)
        .first()
    )
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice Not Found")
    return invoice


@router.put("/{invoice_id}", response_model=schemas.InvoiceResponse)
def update_invoice(
    invoice_id: int,
    payload: schemas.InvoiceUpdate,
    db: Session = Depends(get_db),
):
    invoice = db.query(models.Invoice).filter(models.Invoice.id == invoice_id).first()
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice Not Found")

    if payload.amount is not None:
        invoice.amount = payload.amount
    if payload.status is not None:
        invoice.status = payload.status.lower()
    if payload.internal_note is not None:
        invoice.internal_note = payload.internal_note
    if payload.due_date is not None:
        invoice.due_date = payload.due_date

    db.commit()
    db.refresh(invoice)
    return invoice


@router.delete("/{invoice_id}", status_code=204)
def delete_invoice(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(models.Invoice).filter(models.Invoice.id == invoice_id).first()
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice Not Found")

    if invoice.status == "paid":
        raise HTTPException(status_code=400, detail="Can not delete paid Invoice")

    db.delete(invoice)
    db.commit()
    return Response(status_code=204)

@router.post('/{invoice_id}/payments', response_model=schemas.InvoiceResponse, status_code=201)
def record_invoice_payment(
    invoice_id : int,
    payload : schemas.PaymentCreate,
    db : Session = Depends(get_db),
):
    invoice = (
        db.query(models.Invoice)
        .options(joinedload(models.Invoice.owner), selectinload(models.Invoice.payments))
        .filter(models.Invoice.id == invoice_id)
        .first()
    )

    if invoice is None:
        raise HTTPException(status_code=404, detail = 'Invoice not Found')

    if invoice.status == 'cancelled':
        raise HTTPException(status_code=400, detail='Cannot record payment for a cancelled invoice')

    already_paid = sum(p.amount for p in invoice.payments)
    remaining_balance = round(invoice.amount - already_paid, 2)

    if payload.amount > remaining_balance:
        raise HTTPException(
            status_code = 400,
            detail = f"Payment of {payload.amount} exceeds remaining balance of {remaining_balance}",
        )

    new_payment = models.Payment(
        invoice_id = invoice.id,
        amount = payload.amount,
        payment_date = payload.payment_date or date.today(),
        payment_method = payload.payment_method,
        reference_no = payload.reference_no
    )
    db.add(new_payment)

    new_total_paid = round(already_paid + payload.amount, 2)
    if new_total_paid >= invoice.amount:
        invoice.status = 'paid'
    else:
        invoice.status = 'partial'

    db.commit()
    db.refresh(invoice)
    return invoice


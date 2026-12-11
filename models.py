from sqlalchemy import Column, Date, Integer, String, Float, ForeignKey
from database import Base
from sqlalchemy.orm import relationship
from datetime import date


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)

    # One Customer -> Many Invoices
    invoices = relationship("Invoice", back_populates="owner")


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String(20), default="pending", nullable=False)
    internal_note = Column(String(250), default="")
    due_date = Column(Date, nullable=True)

    # Many Invoices -> One Customer
    owner = relationship("Customer", back_populates="invoices")
    payments = relationship('Payment', back_populates='invoice', cascade='all, delete-orphan')


class Payment(Base):
    __tablename__ = 'payments'

    id = Column(Integer, primary_key = True, index = True)
    invoice_id = Column(Integer, ForeignKey('invoices.id'), nullable=False)
    amount = Column(Float, nullable=False)
    payment_date = Column(Date, default=date.today, nullable=False)
    payment_method = Column(String, default='bank_transfer')
    reference_no = Column(String, default='')

    invoice = relationship('Invoice', back_populates='payments')


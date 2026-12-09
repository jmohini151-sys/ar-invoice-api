from fastapi import FastAPI
import models
from database import engine
from routers import invoices, customers

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Accounts Receivable API (Modular SQLite + SQLAlchemy)")
app.include_router(invoices.router)
app.include_router(customers.router)
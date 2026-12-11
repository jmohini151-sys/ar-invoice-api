from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from database import engine
from routers import invoices, customers

import models
import traceback

DEBUG_MODE = True

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Accounts Receivable API (Modular SQLite + SQLAlchemy)")



@app.exception_handler(Exception)
async def debug_exception_handler(request: Request, exc: Exception):
    if not DEBUG_MODE:
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal Server Error"},
        )

    # Extract the traceback frames and grab the last frame (where the crash happened)
    tb = traceback.extract_tb(exc.__traceback__)
    last_frame = tb[-1] if tb else None

    return JSONResponse(
        status_code=500,
        content={
            "error_type": type(exc).__name__,
            "message": str(exc),
            "file": last_frame.filename if last_frame else "unknown",
            "line": last_frame.lineno if last_frame else "unknown",
            "function": last_frame.name if last_frame else "unknown",
            "code_line": last_frame.line if last_frame else "unknown",
            "full_traceback": traceback.format_exc().splitlines(),
        },
    )



app.include_router(invoices.router)
app.include_router(customers.router)



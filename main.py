import json
import logging
import os
from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Query
from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from sqlmodel import (
    Field,
    Session,
    SQLModel,
    create_engine,
    func,
    select,
)


class JsonFormatter(logging.Formatter):
    """Write each log record as one JSON line, which is easy for tools to parse."""

    def format(self, record):
        return json.dumps(
            {
                "time": self.formatTime(record),
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
            }
        )


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("simplemoney")
logger.addHandler(handler)
logger.setLevel(logging.INFO)


class Account(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    account_type: str  # "current" or "savings"
    opening_balance_pence: int = 0


class AccountCreate(SQLModel):
    name: str
    account_type: Literal["current", "savings"]
    opening_balance_pence: int = 0


class Category(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True)


class CategoryCreate(SQLModel):
    name: str


class Transaction(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    description: str
    amount_pence: int  # negative = expense, positive = income
    transaction_date: date
    account_id: int = Field(foreign_key="account.id")
    category_id: int = Field(foreign_key="category.id")


class TransactionCreate(SQLModel):
    description: str
    amount_pence: int
    transaction_date: date
    account_id: int
    category_id: int


# Use the DATABASE_URL environment variable if set, otherwise fall back to local SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///transactions.db")
engine = create_engine(DATABASE_URL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="Simple Money", lifespan=lifespan)

Instrumentator().instrument(app).expose(app)

TRANSACTIONS_CREATED = Counter(
    "simplemoney_transactions_created_total", "Transactions created"
)


def get_session():
    """Provide a database session to each request, closing it afterwards."""
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # creates any tables that don't exist yet
    SQLModel.metadata.create_all(engine)
    yield


@app.get("/")
def root():
    return {
        "message": "Welcome to Simple Money, Version check 1.0 - Check if deploy worked"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


# Transactions
@app.post("/transactions", response_model=Transaction)
def create_transaction(data: TransactionCreate, session: SessionDep):
    if session.get(Account, data.account_id) is None:
        raise HTTPException(status_code=404, detail="Account not found")
    if session.get(Category, data.category_id) is None:
        raise HTTPException(status_code=404, detail="Category not found")

    transaction = Transaction.model_validate(data)
    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    logger.info(
        "transaction created id=%s account=%s", transaction.id, transaction.account_id
    )
    TRANSACTIONS_CREATED.inc()
    return transaction


@app.get("/transactions", response_model=list[Transaction])
def list_transactions(session: SessionDep):
    return session.exec(select(Transaction)).all()


# Categories
@app.post("/categories", response_model=Category)
def create_category(data: CategoryCreate, session: SessionDep):
    existing = session.exec(select(Category).where(Category.name == data.name)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Category already exists")
    category = Category.model_validate(data)
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


@app.get("/categories", response_model=list[Category])
def list_categories(session: SessionDep):
    return session.exec(select(Category)).all()


# Accounts
@app.post("/accounts", response_model=Account)
def create_account(data: AccountCreate, session: SessionDep):
    account = Account.model_validate(data)
    session.add(account)
    session.commit()
    session.refresh(account)
    return account


@app.get("/accounts", response_model=list[Account])
def list_accounts(session: SessionDep):
    return session.exec(select(Account)).all()


# Balance
@app.get("/accounts/{account_id}/balance")
def get_balance(account_id: int, session: SessionDep):
    account = session.get(Account, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    total = session.exec(
        select(func.coalesce(func.sum(Transaction.amount_pence), 0)).where(
            Transaction.account_id == account_id
        )
    ).one()
    return {
        "account_id": account_id,
        "balance_pence": account.opening_balance_pence + total,
    }


# Monthly Summary
@app.get("/summary")
def monthly_summary(
    session: SessionDep,
    month: str = Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$", examples=["2026-12"]),
):
    # "2026-12" -> start 2026-12-01, end 2027-01-01 (exclusive)
    year, month_number = (int(part) for part in month.split("-"))
    start = date(year, month_number, 1)
    end = (
        date(year + 1, 1, 1) if month_number == 12 else date(year, month_number + 1, 1)
    )

    statement = (
        select(Category.name, func.sum(Transaction.amount_pence))
        .select_from(Transaction)
        .join(Category)
        .where(Transaction.transaction_date >= start)
        .where(Transaction.transaction_date < end)
        .group_by(Category.name)
    )
    rows = session.exec(statement).all()
    return [{"category": name, "total_pence": total} for name, total in rows]


def test_metrics_endpoint(client):
    assert client.get("/metrics").status_code == 200

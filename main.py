from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated, Literal
import os
from fastapi import Depends, FastAPI
from sqlmodel import Field, Session, SQLModel, create_engine, select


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

app = FastAPI(title="Simple Money", lifespan=lifespan)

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
    return {"message": "Welcome to Simple Money"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/transactions", response_model=Transaction)
def create_transaction(data: TransactionCreate, session: SessionDep):
    transaction = Transaction.model_validate(data)
    session.add(transaction)  # stage the new row
    session.commit()  # write it to the databas
    session.refresh(transaction)  # reload it so the generated id is included
    return transaction

@app.get("/transactions", response_model=list[Transaction])
def list_transactions(session: SessionDep):
    return session.exec(select(Transaction)).all()

from fastapi import FastAPI
from contextlib import asynccontextmanager
from datetime import date
from fastapi import FastAPI
from sqlmodel import Field, SQLModel, create_engine
from sqlmodel import Field, Session, SQLModel, create_engine, select
app = FastAPI()

@app.get("/")
def root():
    return {"message": "Welcome to PennyTrack"}

@app.get("/health")
def health():
    return {"status": "ok"}


# --------------------
# SQL
# --------------------
class Transaction(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    description: str
    amount_pence: int  # pence to avoid float errors
    category: str
    transaction_date: date

engine = create_engine("sqlite:///transactions.db")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # creates any tables that don't exist yet
    SQLModel.metadata.create_all(engine)
    yield

app = FastAPI(lifespan=lifespan)

class TransactionCreate(SQLModel):
    """The data a client sends when creating a transaction (no id, the database assigns it)."""

    description: str
    amount_pence: int
    category: str
    transaction_date: date


@app.post("/transactions", response_model=Transaction)
def create_transaction(data: TransactionCreate):
    # Convert the incoming data into a database row object
    transaction = Transaction.model_validate(data)
    with Session(engine) as session:
        session.add(transaction)      # stage the new row
        session.commit()              # write it to the database
        session.refresh(transaction)  # reload it so the generated id is included
        return transaction


@app.get("/transactions", response_model=list[Transaction])
def list_transactions():
    with Session(engine) as session:
        return session.exec(select(Transaction)).all()
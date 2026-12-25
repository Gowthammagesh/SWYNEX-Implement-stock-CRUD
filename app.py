from contextlib import asynccontextmanager
from pathlib import Path
import csv
import sqlite3
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, ConfigDict

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "inventory.db"
INPUT_CSV = BASE_DIR / "data" / "practice-data.csv"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS stock (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT NOT NULL,
                name TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity >= 0),
                reorder_level INTEGER NOT NULL CHECK(reorder_level >= 0),
                role TEXT NOT NULL
            )
        """)
        conn.commit()

def seed_from_csv():
    """Import the supplied 24-row synthetic dataset once into an empty database."""
    init_db()
    with get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) FROM stock").fetchone()[0]
        if count == 0 and INPUT_CSV.exists():
            with INPUT_CSV.open(newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    conn.execute(
                        """INSERT INTO stock (sku, name, quantity, reorder_level, role)
                           VALUES (?, ?, ?, ?, ?)""",
                        (row["sku"], row["name"], int(row["quantity"]),
                         int(row["reorder_level"]), row["role"])
                    )
            conn.commit()

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_from_csv()
    yield

app = FastAPI(
    title="SWYNEX Inventory API",
    description="Simulated inventory CRUD service for internship Task 2.",
    version="1.0.0",
    lifespan=lifespan
)

class StockCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    sku: str = Field(min_length=1)
    name: str = Field(min_length=1)
    quantity: int = Field(ge=0)
    reorder_level: int = Field(ge=0)
    role: str = Field(min_length=1)

class StockUpdate(StockCreate):
    pass

def row_to_dict(row):
    return dict(row)

@app.get("/")
def home():
    return {"message": "SWYNEX Inventory API is running", "docs": "/docs"}

@app.get("/stock")
def list_stock(sku: Optional[str] = Query(default=None)):
    with get_connection() as conn:
        if sku:
            rows = conn.execute(
                "SELECT * FROM stock WHERE sku = ? ORDER BY id", (sku,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM stock ORDER BY id").fetchall()
    return [row_to_dict(r) for r in rows]

@app.get("/stock/{stock_id}")
def get_stock(stock_id: int):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM stock WHERE id = ?", (stock_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Stock record not found")
    return row_to_dict(row)

@app.post("/stock", status_code=201)
def create_stock(stock: StockCreate):
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO stock (sku, name, quantity, reorder_level, role)
               VALUES (?, ?, ?, ?, ?)""",
            (stock.sku, stock.name, stock.quantity, stock.reorder_level, stock.role)
        )
        conn.commit()
        row = conn.execute("SELECT * FROM stock WHERE id = ?", (cur.lastrowid,)).fetchone()
    return row_to_dict(row)

@app.put("/stock/{stock_id}")
def replace_stock(stock_id: int, stock: StockUpdate):
    with get_connection() as conn:
        cur = conn.execute(
            """UPDATE stock SET sku=?, name=?, quantity=?, reorder_level=?, role=?
               WHERE id=?""",
            (stock.sku, stock.name, stock.quantity, stock.reorder_level, stock.role, stock_id)
        )
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Stock record not found")
        row = conn.execute("SELECT * FROM stock WHERE id = ?", (stock_id,)).fetchone()
    return row_to_dict(row)

@app.patch("/stock/{stock_id}/quantity")
def update_quantity(stock_id: int, quantity: int = Query(ge=0)):
    with get_connection() as conn:
        cur = conn.execute("UPDATE stock SET quantity=? WHERE id=?", (quantity, stock_id))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Stock record not found")
        row = conn.execute("SELECT * FROM stock WHERE id=?", (stock_id,)).fetchone()
    return row_to_dict(row)

@app.delete("/stock/{stock_id}", status_code=200)
def delete_stock(stock_id: int):
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM stock WHERE id=?", (stock_id,))
        conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Stock record not found")
    return {"message": "Stock record deleted", "id": stock_id}

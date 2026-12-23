from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import sqlite3

app = FastAPI(
    title="Authentic Cosmetic AI",
    description="Customer Reply and Product Suggestion Backend",
    version="1.0.0"
)

DB_NAME = "products.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                image_url TEXT DEFAULT '',
                details TEXT DEFAULT '',
                benefits TEXT DEFAULT '',
                usage TEXT DEFAULT ''
            )
        """)


create_table()


class Product(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(ge=0)
    image_url: str = ""
    details: str = ""
    benefits: str = ""
    usage: str = ""


@app.get("/")
def home():
    return {
        "message": "Welcome to Authentic Cosmetic AI",
        "status": "Backend is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/api/products")
def get_products():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT id, name, price, image_url,
                   details, benefits, usage
            FROM products ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]


@app.post("/api/products")
def add_product(product: Product):
    with get_db() as conn:
        cursor = conn.execute("""
            INSERT INTO products
            (name, price, image_url, details, benefits, usage)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            product.name,
            product.price,
            product.image_url,
            product.details,
            product.benefits,
            product.usage
        ))

        product_id = cursor.lastrowid

    return {
        "message": "Product added successfully",
        "id": product_id
    }


@app.get("/api/products/{product_id}")
def get_product(product_id: int):
    with get_db() as conn:
        row = conn.execute("""
            SELECT id, name, price, image_url,
                   details, benefits, usage
            FROM products WHERE id = ?
        """, (product_id,)).fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return dict(row)


@app.put("/api/products/{product_id}")
def update_product(product_id: int, product: Product):
    with get_db() as conn:
        cursor = conn.execute("""
            UPDATE products
            SET name = ?, price = ?, image_url = ?,
                details = ?, benefits = ?, usage = ?
            WHERE id = ?
        """, (
            product.name,
            product.price,
            product.image_url,
            product.details,
            product.benefits,
            product.usage,
            product_id
        ))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

    return {"message": "Product updated successfully"}


@app.delete("/api/products/{product_id}")
def delete_product(product_id: int):
    with get_db() as conn:
        cursor = conn.execute(
            "DELETE FROM products WHERE id = ?",
            (product_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

    return {"message": "Product deleted successfully"}

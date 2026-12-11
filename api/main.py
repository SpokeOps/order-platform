"""Order API: products and orders for Halbreck Supply."""
import json
import os
import time

import psycopg
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient, ServiceBusMessage
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from redis import Redis
from redis_entraid.cred_provider import create_from_default_azure_credential

app = FastAPI(title="Halbreck Orders", version="1.2.2")
identity = DefaultAzureCredential()
while "PRODUCTS_CACHE_SECONDS" not in os.environ:  # how long the product list stays in the cache
    time.sleep(1)
PRODUCTS_CACHE_SECONDS = int(os.environ["PRODUCTS_CACHE_SECONDS"])
POSTGRES_SCOPE = "https://ossrdbms-aad.database.windows.net/.default"
cache = Redis(
    host=os.environ["REDIS_HOSTNAME"], port=10000, ssl=True, decode_responses=True,
    credential_provider=create_from_default_azure_credential(("https://redis.azure.com/.default",)),
)


def database():
    """Sign in to PostgreSQL as the app's own identity. No password is stored."""
    return psycopg.connect(
        os.environ["DATABASE_URL"],
        user=os.environ["DATABASE_AAD_USER"],
        password=identity.get_token(POSTGRES_SCOPE).token,
    )


class NewOrder(BaseModel):
    sku: str
    qty: int = Field(gt=0)
    customer: int | None = None


@app.get("/")
def root():
    return {"service": "orders", "version": app.version}


@app.get("/products")
def list_products():
    saved = cache.get("products")
    if saved:
        return json.loads(saved)
    with database() as db:
        rows = db.execute("select sku, name, on_hand from products order by sku").fetchall()
    products = [{"sku": r[0], "name": r[1], "on_hand": r[2]} for r in rows]
    cache.set("products", json.dumps(products), ex=PRODUCTS_CACHE_SECONDS)
    return products


@app.post("/orders", status_code=201)
def place_order(order: NewOrder):
    with database() as db:
        if not db.execute("select 1 from products where sku = %s", (order.sku,)).fetchone():
            raise HTTPException(404, "No product has that SKU.")
        if order.customer is not None and not db.execute(
            "select 1 from customers where number = %s", (order.customer,)
        ).fetchone():
            raise HTTPException(404, "No customer has that number.")
        number, status = db.execute(
            "insert into orders (sku, qty, customer) values (%s, %s, %s) returning number, status",
            (order.sku, order.qty, order.customer),
        ).fetchone()
    with ServiceBusClient(os.environ["SERVICEBUS_NAMESPACE_FQDN"], identity) as bus:
        with bus.get_queue_sender(os.environ["SERVICEBUS_QUEUE"]) as queue:
            queue.send_messages(ServiceBusMessage(json.dumps({"number": number, "sku": order.sku, "qty": order.qty})))
    return {"number": number, "sku": order.sku, "qty": order.qty, "status": status}


@app.get("/orders/{number}")
def read_order(number: int):
    with database() as db:
        row = db.execute("select number, sku, qty, status from orders where number = %s", (number,)).fetchone()
    if not row:
        raise HTTPException(404, "No order has that number.")
    return {"number": row[0], "sku": row[1], "qty": row[2], "status": row[3]}


@app.get("/warehouses")
def list_warehouses():
    with database() as db:
        rows = db.execute("select code, city, state from warehouses order by code").fetchall()
    return [{"code": r[0], "city": r[1], "state": r[2]} for r in rows]


@app.get("/stock/{sku}")
def read_stock(sku: str):
    with database() as db:
        rows = db.execute(
            "select w.code, s.on_hand from stock s join warehouses w on w.code = s.warehouse"
            " where s.sku = %s order by w.code", (sku,)
        ).fetchall()
    if not rows:
        raise HTTPException(404, "No stock is held for that SKU.")
    return [{"warehouse": r[0], "on_hand": r[1]} for r in rows]


@app.get("/customers/{number}")
def read_customer(number: int):
    with database() as db:
        row = db.execute("select number, name, city from customers where number = %s", (number,)).fetchone()
    if not row:
        raise HTTPException(404, "No customer has that number.")
    return {"number": row[0], "name": row[1], "city": row[2]}

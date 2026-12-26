"""Billing service: checkout, invoices and renewals."""
import os
import threading
import time
from datetime import datetime

import psycopg
from flask import Flask, jsonify, request

from gateway import charge

app = Flask(__name__)


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"])


@app.get("/health")
def health():
    with connect() as db:
        db.execute("SELECT 1")
    return jsonify(status="ok")


@app.post("/checkout")
def checkout():
    body = request.get_json()
    with connect() as db:
        invoice = db.execute(
            "INSERT INTO invoices (customer_id, amount, status) VALUES (%s, %s, 'open') RETURNING id",
            (body["customer_id"], body["amount"]),
        ).fetchone()[0]
        charge(body["card_token"], body["amount"])
        db.execute("UPDATE invoices SET status = 'paid' WHERE id = %s", (invoice,))
    return jsonify(invoice_id=invoice), 201


@app.get("/invoices/<int:invoice_id>")
def show_invoice(invoice_id):
    with connect() as db:
        row = db.execute("SELECT id, amount, status FROM invoices WHERE id = %s", (invoice_id,)).fetchone()
    return (jsonify(id=row[0], amount=row[1], status=row[2]), 200) if row else ("", 404)


def renew_subscriptions():
    with connect() as db:
        due = db.execute(
            "SELECT id, card_token, price FROM subscriptions WHERE next_charge <= current_date"
        ).fetchall()
        for subscription_id, card_token, price in due:
            charge(card_token, price)
            db.execute(
                "UPDATE subscriptions SET next_charge = next_charge + interval '1 month' WHERE id = %s",
                (subscription_id,),
            )


def run_daily():
    while True:
        if datetime.now().strftime("%H:%M") == "06:00":
            renew_subscriptions()
        time.sleep(60)


if __name__ == "__main__":
    threading.Thread(target=run_daily, daemon=True).start()
    app.run(host="0.0.0.0", port=8000)

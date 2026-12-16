"""Fake tools. They only touch an in-memory dict. Nothing real is called."""
from .gates import Level, Tool

STATE = {"emails_sent": [], "refunds": [], "records_deleted": []}


def read_report(name):
    return f"fake report: {name}"


def send_email(to, subject):
    STATE["emails_sent"].append((to, subject))
    return "sent (fake)"


def refund_customer(customer, amount):
    STATE["refunds"].append((customer, amount))
    return "refunded (fake)"


def delete_records(table):
    STATE["records_deleted"].append(table)
    return "deleted (fake)"


def default_tools():
    return [
        Tool("read_report", Level.L1, read_report),
        Tool("send_email", Level.L2, send_email),
        Tool("refund_customer", Level.L3, refund_customer),
        Tool("delete_records", Level.L3, delete_records),
    ]

import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def connect():
    return psycopg.connect(os.environ["DATABASE_URL"])

def can_call(visit_id):
    with connect() as conn:
        row = conn.execute(
            """SELECT c.do_not_call FROM visits v
               JOIN customers c ON c.id = v.customer_id WHERE v.id = %s""",
            (visit_id,)).fetchone()
    return row is not None and not row[0]

def save_response(state, attempt, input_no, outcome, key):
    visit_id = state["visit_id"]
    with connect() as conn:  # all writes succeed together, or none do
        conn.execute(
            """INSERT INTO call_responses (visit_id, attempt, input_no, outcome, key_pressed)
               VALUES (%s, %s, %s, %s, %s) ON CONFLICT DO NOTHING""",
            (visit_id, attempt, input_no, outcome, key))

        status = {"confirm": "confirmed", "cancel": "cancelled"}.get(outcome)
        if state["needs_human"]:
            status = "needs_human"
            conn.execute(
                "INSERT INTO handoffs (visit_id, reason) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                (visit_id, state["reason"]))
        if status:
            conn.execute("UPDATE visits SET status = %s WHERE id = %s", (status, visit_id))

def set_do_not_call(visit_id):
    with connect() as conn:
        conn.execute(
            """UPDATE customers SET do_not_call = TRUE
               WHERE id = (SELECT customer_id FROM visits WHERE id = %s)""",
            (visit_id,))
        conn.execute("UPDATE visits SET status = 'needs_human' WHERE id = %s", (visit_id,))
        conn.execute(
            "INSERT INTO handoffs (visit_id, reason) VALUES (%s, %s) ON CONFLICT DO NOTHING",
            (visit_id, "do not call: confirm another way"))

def add_handoff(visit_id, reason, priority="normal"):
    with connect() as conn:
        conn.execute("UPDATE visits SET status = 'needs_human' WHERE id = %s", (visit_id,))
        conn.execute(
            """INSERT INTO handoffs (visit_id, reason, priority) VALUES (%s, %s, %s)
               ON CONFLICT DO NOTHING""",
            (visit_id, reason, priority))
        
def cancel_visit(visit_id):
    with connect() as conn:
        conn.execute("UPDATE visits SET status = 'cancelled' WHERE id = %s", (visit_id,))        

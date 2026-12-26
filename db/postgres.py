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
        conn.execute("UPDATE schedule SET status = 'released' WHERE visit_id = %s", (visit_id,))
SLOTS = ["09-11", "11-13", "14-16", "16-18"]

def hold_slot(visit_id, slot):
    for attempt in range(3):  # retry if someone else grabs the same technician
        with connect() as conn:
            conn.execute("""UPDATE schedule SET status = 'released'
                            WHERE visit_id = %s AND status IN ('held','booked')""", (visit_id,))
            row = conn.execute(
                """INSERT INTO schedule (visit_id, technician_id, visit_date, slot, status, reason)
                   SELECT v.id, t.id, v.visit_date, %(slot)s::text, 'held', 'customer asked for this slot'
                   FROM visits v CROSS JOIN technicians t
                   WHERE v.id = %(visit)s AND NOT EXISTS (
                       SELECT 1 FROM schedule s
                       WHERE s.technician_id = t.id AND s.visit_date = v.visit_date
                         AND s.slot = %(slot)s::text AND s.status IN ('held','booked'))
                   ORDER BY t.id LIMIT 1
                   ON CONFLICT DO NOTHING RETURNING id""",
                {"visit": visit_id, "slot": slot}).fetchone()
            if row:
                return True
            conn.rollback()  # keep the old slot if the new one is full
    return False

def free_slots(visit_id):
    with connect() as conn:
        rows = conn.execute(
            """SELECT x.slot FROM unnest(%s::text[]) AS x(slot), visits v
               WHERE v.id = %s AND
                 (SELECT count(*) FROM schedule s WHERE s.visit_date = v.visit_date
                    AND s.slot = x.slot AND s.status IN ('held','booked'))
                 < (SELECT count(*) FROM technicians)""",
            (SLOTS, visit_id)).fetchall()
    return [row[0] for row in rows]               

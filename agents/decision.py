from datetime import date

from db.mongo import db
from db.postgres import connect, hold_slot, add_handoff, SLOTS

def draft_schedule():
    with connect() as conn:
        visits = conn.execute(
            """SELECT v.id, v.requested_slot, s.slot,
                      w.visit_id IS NOT NULL AS from_waiting,
                      EXISTS (SELECT 1 FROM handoffs h WHERE h.visit_id = v.id
                              AND h.priority = 'urgent') AS urgent,
                      (SELECT string_agg(h.reason, '; ') FROM handoffs h
                       WHERE h.visit_id = v.id) AS problem,
                      v.status
               FROM visits v
               LEFT JOIN waiting_list w ON w.visit_id = v.id
               LEFT JOIN schedule s ON s.visit_id = v.id AND s.status IN ('held','booked')
               WHERE v.status <> 'cancelled'
                 AND (w.visit_id IS NULL OR v.status = 'confirmed')
               ORDER BY urgent DESC, (s.slot IS NULL), w.urgency DESC NULLS FIRST,
                        w.added_at NULLS FIRST, v.id""").fetchall()

    for visit_id, requested, held, from_waiting, urgent, problem, status in visits:
        if held is None:  # try the booked time first, then any other
            choices = [requested] + [s for s in SLOTS if s != requested]
            if urgent:
                choices = SLOTS  # earliest possible
            if not any(hold_slot(visit_id, slot) for slot in choices):
                add_handoff(visit_id, "no free place tomorrow")
                continue

        if urgent:
            reason = "Urgent safety case, a human must call first"
        elif problem:
            reason = "Held for a human: " + problem
        elif from_waiting:
            reason = "Waiting list customer confirmed, fills a free place"
        elif status == "confirmed":
            reason = "Confirmed by customer"
        else:
            reason = "Not confirmed yet, slot kept"

        with connect() as conn:
            conn.execute("""UPDATE schedule SET reason = %s
                            WHERE visit_id = %s AND status IN ('held','booked')""",
                         (reason, visit_id))

def schedule_rows():
    with connect() as conn:
        return conn.execute(
            """SELECT t.name, s.slot, s.visit_id, s.status, s.reason
               FROM schedule s JOIN technicians t ON t.id = s.technician_id
               WHERE s.status IN ('held','booked')
               ORDER BY t.name, s.slot""").fetchall()

def waiting_to_call():
    with connect() as conn:
        free = conn.execute(
            """SELECT (SELECT count(*) FROM technicians) * 4
                    - (SELECT count(*) FROM schedule WHERE status IN ('held','booked'))""").fetchone()[0]
        rows = conn.execute(
            """SELECT v.id FROM waiting_list w
               JOIN visits v ON v.id = w.visit_id
               JOIN customers c ON c.id = v.customer_id
               WHERE v.status = 'waiting' AND NOT c.do_not_call
               ORDER BY w.urgency DESC, w.added_at LIMIT %s""", (max(free, 0),)).fetchall()
    return [row[0] for row in rows]

def finalise():
    with connect() as conn:  # only confirmed visits become booked
        conn.execute(
            """UPDATE schedule s SET status = 'booked' FROM visits v
               WHERE v.id = s.visit_id AND s.status = 'held' AND v.status = 'confirmed'""")
    for technician, slot, visit_id, status, reason in schedule_rows():
        key = {"visit_id": visit_id, "call_date": date.today().isoformat()}
        db.schedule_logs.replace_one(key, {**key, "technician": technician, "slot": slot,
                                           "status": status, "reason": reason,
                                           "sent_to_human": status == "held"}, upsert=True)
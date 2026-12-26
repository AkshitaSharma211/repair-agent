BEGIN;
INSERT INTO schedule (visit_id, technician_id, visit_date, slot, status, reason)
VALUES (1, 1, CURRENT_DATE + 1, '09-11', 'booked', 'test');
-- Same technician, date and slot: this MUST fail
INSERT INTO schedule (visit_id, technician_id, visit_date, slot, status, reason)
VALUES (2, 1, CURRENT_DATE + 1, '09-11', 'booked', 'test');
ROLLBACK;
INSERT INTO technicians (name) VALUES ('Ravi'), ('Imran'), ('Suresh');

-- Mock numbers only. Customers 1-10 are booked, 11-14 are waiting.
INSERT INTO customers (name, phone)
SELECT n, '+91-00000-' || lpad(i::text, 5, '0')
FROM unnest(ARRAY['Asha','Vikram','Neha','Farhan','Pooja','Rahul','Meena',
                  'Arjun','Kavita','Sanjay','Divya','Karan','Ritu','Manoj'])
     WITH ORDINALITY AS t(n, i);

INSERT INTO visits (customer_id, appliance, visit_date, requested_slot, status)
SELECT i,
       (ARRAY['washing_machine','refrigerator','ac','microwave','geyser'])[1 + i % 5],
       CURRENT_DATE + 1,
       (ARRAY['09-11','11-13','14-16','16-18'])[1 + (i - 1) % 4],
       CASE WHEN i <= 10 THEN 'booked' ELSE 'waiting' END
FROM generate_series(1, 14) AS i;

INSERT INTO waiting_list (visit_id, urgency, added_at)
SELECT i, 0, now() - (15 - i) * interval '1 hour' FROM generate_series(11, 14) AS i;
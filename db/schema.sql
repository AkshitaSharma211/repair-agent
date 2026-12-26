CREATE TABLE customers (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  phone TEXT NOT NULL UNIQUE,
  do_not_call BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE technicians (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL
);

CREATE TABLE visits (
  id SERIAL PRIMARY KEY,
  customer_id INT NOT NULL REFERENCES customers(id),
  appliance TEXT NOT NULL,
  visit_date DATE NOT NULL,
  requested_slot TEXT CHECK (requested_slot IN ('09-11','11-13','14-16','16-18')),
  status TEXT NOT NULL DEFAULT 'booked'
    CHECK (status IN ('booked','confirmed','cancelled','waiting','needs_human'))
);

CREATE TABLE waiting_list (
  visit_id INT PRIMARY KEY REFERENCES visits(id),
  urgency INT NOT NULL DEFAULT 0,
  added_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE call_responses (
  id SERIAL PRIMARY KEY,
  visit_id INT NOT NULL REFERENCES visits(id),
  call_date DATE NOT NULL DEFAULT CURRENT_DATE,
  attempt INT NOT NULL,
  input_no INT NOT NULL DEFAULT 1,
  outcome TEXT NOT NULL
    CHECK (outcome IN ('confirm','cancel','reschedule','no_answer','wrong_key')),
  key_pressed TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (visit_id, call_date, attempt, input_no)
);

CREATE TABLE schedule (
  id SERIAL PRIMARY KEY,
  visit_id INT NOT NULL REFERENCES visits(id),
  technician_id INT NOT NULL REFERENCES technicians(id),
  visit_date DATE NOT NULL,
  slot TEXT NOT NULL CHECK (slot IN ('09-11','11-13','14-16','16-18')),
  status TEXT NOT NULL CHECK (status IN ('held','booked','released')),
  reason TEXT NOT NULL
);

-- A technician cannot take two jobs in one slot
CREATE UNIQUE INDEX one_job_per_slot
  ON schedule (technician_id, visit_date, slot) WHERE status IN ('held','booked');
-- A visit cannot occupy two slots
CREATE UNIQUE INDEX one_slot_per_visit
  ON schedule (visit_id) WHERE status IN ('held','booked');

CREATE TABLE handoffs (
  id SERIAL PRIMARY KEY,
  visit_id INT NOT NULL REFERENCES visits(id),
  reason TEXT NOT NULL,
  priority TEXT NOT NULL DEFAULT 'normal' CHECK (priority IN ('normal','urgent')),
  resolved BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (visit_id, reason)
);
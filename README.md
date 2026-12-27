# Voice AI agent: repair visit confirmation (text simulation)

An appliance repair service has 10 visits tomorrow, 3 technicians and 4 waiting customers.
This project confirms each visit, collects details and builds the technician schedule. All data is mock data.

## Flow and design
- [Flow diagram](docs/flow.md)
- [Integration design](docs/integration.md)
- [Test results](docs/results.md)

## Setup
Needs Python 3.11, Docker Desktop, a Groq API key and (for traces) a LangSmith key.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add your keys
docker compose up -d          # creates both databases and loads mock data
```

If your LangSmith account is not in the default US region, also set `LANGSMITH_ENDPOINT` in `.env`.
To start again with fresh data and a new "tomorrow" (this erases everything): `docker compose down -v && docker compose up -d`

## Run
```bash
python call.py        # one customer call (visit id 1-10, waiting list 11-14)
python schedule.py    # draft the schedule, review it, approve it
python -m pytest -q   # tests
```

## Main decisions
- **The model only understands language. Python makes every decision** (safety, cancellation, booking, scheduling).
- **Double booking is blocked by the database**: a partial unique index on technician, date and slot.
- **Danger words are checked before the model**, so the safety message does not depend on it. The model can also mark a reply urgent.
- **Gas has its own safety message**, because touching a switch near a leak is dangerous.
- A visit is cancelled only on a clear cancel. No answer and unclear cases go to a human.
- Slots are 09-11, 11-13, 14-16 and 16-18. No answer: 2 retries. Wrong key: 3 attempts.
- LangGraph saves state after each input, so a call can resume. The schedule graph pauses for human approval.

## Why two databases
**PostgreSQL** holds customers, visits, technicians, waiting list, call responses, schedule and handoffs.
These records are related and need rules (foreign keys, unique slot).

**MongoDB** holds call transcripts, extracted JSON and decision logs.
These are documents whose shape differs from call to call.

### Tomorrow's schedule by technician
```sql
SELECT t.name, s.slot, c.name AS customer, v.appliance, s.status, s.reason
FROM schedule s
JOIN technicians t ON t.id = s.technician_id
JOIN visits v ON v.id = s.visit_id
JOIN customers c ON c.id = v.customer_id
WHERE s.visit_date = CURRENT_DATE + 1 AND s.status IN ('held','booked')
ORDER BY t.name, s.slot;
```

Run it with `docker compose exec postgres psql -U agent -d repair`.
"Tomorrow" is set when the database is first created.

### Cases sent to a human (MongoDB)
```bash
docker compose exec mongo mongosh repair --quiet --eval "db.decision_logs.find({sent_to_human: true})"
docker compose exec mongo mongosh repair --quiet --eval "db.transcripts.findOne()"
```

## LangSmith traces
- Successful call: https://aws.smith.langchain.com/public/f90cb27e-38e9-452c-a206-b5cfda5a3224/r/01a2b6c9-e1df-734d-8291-239c309667a7
- Failed model call: https://aws.smith.langchain.com/public/dcf2ef1c-ff7c-44c3-b47e-dda8285e0bbe/r/01a2b6ca-a61c-72af-a06f-87edf3f58413 (caused on purpose with a wrong API key; the program retried once, then sent the case to a human)

## Fine-tuning samples
[data/finetune_samples.jsonl](data/finetune_samples.jsonl) has 10 examples. No model was trained.

## Limitations
- Text simulation only. No voice or telephony.
- No answer retries happen immediately, not after a delay.
- The danger word list is small and can miss phrasings.
- An urgent reply found only by the model gets the electrical safety message, even for gas.
- For a vague time, the two offered slots are not checked for space before they are offered.
- A human cannot mark a handoff as resolved in this version.
- One call per visit per day; a finished call cannot be repeated without resetting the data.
- Extraction accuracy has not been measured on a labelled set.
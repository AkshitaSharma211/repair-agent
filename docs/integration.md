# Integration with an existing booking platform (design only)

```mermaid
flowchart LR
    P[Booking platform] -->|"webhook: booking changed"| A[Agent service]
    A -->|"GET /visits?date="| P
    A -->|"PATCH /visits/{id}"| P
    A -->|"POST /handoffs"| P
    T[Telephony provider] -->|"webhook: key press, no answer, speech"| A
    A -->|start call| T
    A -->|"webhook: schedule.ready, case.urgent"| P
    A --- DB[(PostgreSQL: state)]
    A --- MG[(MongoDB: transcripts, logs)]
```

## APIs
| Call | Purpose |
| --- | --- |
| GET /visits?date= | Fetch tomorrow's visits |
| PATCH /visits/{id} | Send status and preferred slot |
| POST /handoffs | Create a task for a human, with priority |

## Tables
The platform owns customers and visits. The agent stores call_responses, schedule and handoffs,
plus an external_id to match the platform's records (not in the current schema).

## Failure handling
| Failure | Response |
| --- | --- |
| Fake webhook | Check the signature, reject if wrong |
| Same webhook twice | Idempotency key, process once |
| Platform API down | Retry with backoff, then a dead-letter queue |
| Model down or bad output | Retry once, then a human |
| Telephony down | Give staff a manual call list |
| Two bookings for one slot | Database unique index rejects the second |
| Visit changed during a call | Re-read the visit before saving |

# Flow

## Customer call (graph/build.py)
```mermaid
flowchart TD
    A[Customer input] --> R{stage?}
    R -->|menu| C[Calling agent]
    R -->|details| D[Detail agent]
    C -->|1 confirm / 3 reschedule| D
    C -->|2 cancel| X[Visit cancelled]
    C -->|no answer or wrong key 3 times| H[Human queue]
    D --> S{Danger words?}
    S -->|yes| U[Safety message + urgent handoff]
    S -->|no| M[Model fills the form]
    M -->|question| Q[Search FAQ and prices]
    Q -->|not found| H
    M -->|preferred slot| B[Hold a technician]
    B -->|slot full| O[Offer nearest free slots]
    M -->|not home| N[Ask: reschedule or cancel]
    M -->|do not call| H
    M -->|model fails twice| H
```
Each input is one graph run. State is saved in PostgreSQL.

## Schedule (graph/schedule_graph.py)
```mermaid
flowchart LR
    A[Draft schedule: urgent first] --> B[Human review: graph pauses]
    B -->|yes| C[Confirmed visits become booked]
    B -->|no| D[Nothing is finalised]
```

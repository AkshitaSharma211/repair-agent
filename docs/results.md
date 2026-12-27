# Results for the 8 test cases

| # | Customer behaviour | What the system does | Automated test |
| --- | --- | --- | --- |
| 1 | Presses 7 | Repeats the menu; after 3 tries, a human | test_calling.py |
| 2 | Does not answer | Retries twice, then a human; never cancels | test_calling.py |
| 3 | Confirms, then will not be home | Asks reschedule or cancel; unclear goes to a human | test_cases.py |
| 4 | After lunch, maybe | Offers two slots; if still unclear, holds one and sends to a human | test_cases.py |
| 5 | Slot already full | Offers the nearest free slots; if none or refused, a human | test_cases.py |
| 6 | Burning smell | Safety message, urgent handoff | test_cases.py |
| 7 | Asks the repair cost | Does not invent a price; notes it for a human | test_cases.py |
| 8 | Do not call me again | Sets the flag, apologises, ends; a human follows up | test_cases.py |

The automated tests use stand-ins for the model and database, so they check decision logic only.

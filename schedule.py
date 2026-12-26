import os
from datetime import date

from dotenv import load_dotenv
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.types import Command

from graph.schedule_graph import builder

load_dotenv()
config = {"configurable": {"thread_id": f"schedule-{date.today()}"}}

def show(state):
    for technician, slot, visit_id, status, reason in state["rows"]:
        print(f"{technician:7} {slot}  visit {visit_id:<3} {status:7} {reason}")
    print("Waiting list to call:", state["to_call"])

with PostgresSaver.from_conn_string(os.environ["DATABASE_URL"]) as saver:
    saver.setup()
    graph = builder.compile(checkpointer=saver)
    state = graph.invoke({"approved": False}, config)  # stops at the review
    show(state)
    answer = input("Approve this schedule? (yes/no)\n> ")
    state = graph.invoke(Command(resume=answer), config)
    print("Approved:", state["approved"])
    show(state)
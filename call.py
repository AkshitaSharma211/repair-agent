import os
from datetime import date

from dotenv import load_dotenv
from langgraph.checkpoint.postgres import PostgresSaver

from agents.calling import MENU
from db.postgres import can_call
from graph.build import builder

load_dotenv()
visit_id = int(input("Visit id (1-10): "))
config = {"configurable": {"thread_id": f"visit-{visit_id}-{date.today()}"}}

with PostgresSaver.from_conn_string(os.environ["DATABASE_URL"]) as saver:
    saver.setup()  # creates the checkpoint tables
    graph = builder.compile(checkpointer=saver)

    state = graph.get_state(config).values  # empty for a new call
    if not state:
        if not can_call(visit_id):
            raise SystemExit("Do not call this customer (or visit not found).")
        state = {"visit_id": visit_id, "stage": "menu", "wrong_key_count": 0,
                 "no_answer_count": 0, "needs_human": False, "reason": "", "reply": MENU}

    while state["stage"] != "done":
        text = input((state["reply"] or MENU) + "\n> ").strip()
        state = graph.invoke({**state, "input": text}, config)
        if state.get("note"):
            print(state["note"])

    print(state["reply"])
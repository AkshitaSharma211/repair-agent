from agents.detail import new_state, handle_reply
from db.postgres import can_call, set_do_not_call, add_handoff, cancel_visit
from db.mongo import save_call

visit_id = int(input("Visit id (1-10): "))
if not can_call(visit_id):
    raise SystemExit("Do not call this customer (or visit not found).")

state = new_state()
while not state["done"]:
    state = handle_reply(state, input(state["reply"] + "\n> "))
    if state.get("note"):
        print(state["note"])

for q in state.get("unanswered", []):
    add_handoff(visit_id, "unanswered question: " + q)
if state["action"] == "do_not_call":
    set_do_not_call(visit_id)
elif state["action"] == "cancel":
    cancel_visit(visit_id)
elif state["action"] == "handoff":
    add_handoff(visit_id, state["reason"])

if state["action"] == "urgent":
    add_handoff(visit_id, state["reason"], "urgent")
print("Collected:", state["details"])

save_call(visit_id, state)
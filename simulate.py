from agents.calling import MENU, handle_key
from db.postgres import can_call, save_response

visit_id = int(input("Visit id (1-10): "))
if not can_call(visit_id):
    raise SystemExit("Do not call this customer (or visit not found).")

state = dict(visit_id=visit_id, stage="menu", wrong_key_count=0,
             no_answer_count=0, needs_human=False, reason="", reply="")
print(MENU)

while state["stage"] == "menu":
    key = input("Key (Enter = no answer): ").strip() or None
    attempt = state["no_answer_count"] + 1
    input_no = state["wrong_key_count"] + 1
    state, outcome = handle_key(state, key)
    save_response(state, attempt, input_no, outcome, key)
    print(state["reply"])
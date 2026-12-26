from langgraph.graph import StateGraph, START, END

from agents.calling import handle_key
from agents.detail import handle_reply, new_state, QUESTIONS
from db.mongo import save_call
from db.postgres import save_response, add_handoff, cancel_visit, set_do_not_call
from graph.state import CallState

def route(state):
    return {"menu": "calling", "details": "detail"}.get(state["stage"], END)

def calling(state):
    key = state.get("input") or None
    attempt = state["no_answer_count"] + 1
    input_no = state["wrong_key_count"] + 1
    s, outcome = handle_key(state, key)
    save_response(s, attempt, input_no, outcome, key)
    if s["stage"] == "details":
        s = {**new_state(), **s}
        if outcome == "reschedule":
            s["question"] = QUESTIONS["preferred_slot"]
    if s["stage"] == "done":
        action = "handoff" if s["needs_human"] else outcome
        save_call(s["visit_id"], {**s, "action": action, "details": {}})
    return s

def detail(state):
    s = handle_reply(state, state["input"])
    if s["done"]:
        s["stage"] = "done"
        visit_id = s["visit_id"]
        if s["action"] == "do_not_call":
            set_do_not_call(visit_id)
        elif s["action"] == "cancel":
            cancel_visit(visit_id)
        elif s["action"] == "handoff":
            add_handoff(visit_id, s["reason"])
        elif s["action"] == "urgent":
            add_handoff(visit_id, s["reason"], "urgent")
        for q in s.get("unanswered", []):
            add_handoff(visit_id, "unanswered question: " + q)
        save_call(visit_id, s)
    return s

builder = StateGraph(CallState)
builder.add_node("calling", calling)
builder.add_node("detail", detail)
builder.add_conditional_edges(START, route, ["calling", "detail", END])
builder.add_edge("calling", END)
builder.add_edge("detail", END)
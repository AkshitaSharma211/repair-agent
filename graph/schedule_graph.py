from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from agents.decision import draft_schedule, schedule_rows, waiting_to_call, finalise

class ScheduleState(TypedDict, total=False):
    rows: list
    to_call: list
    approved: bool

def draft(state):
    draft_schedule()
    return {"rows": schedule_rows(), "to_call": waiting_to_call(), "approved": False}

def review(state):  # pauses here until a person answers
    answer = interrupt("Approve this schedule? (yes/no)")
    return {"approved": answer.strip().lower() == "yes"}

def save(state):
    if state["approved"]:
        finalise()
        return {"rows": schedule_rows()}
    return {}

builder = StateGraph(ScheduleState)
builder.add_node("draft", draft)
builder.add_node("review", review)
builder.add_node("save", save)
builder.add_edge(START, "draft")
builder.add_edge("draft", "review")
builder.add_edge("review", "save")
builder.add_edge("save", END)
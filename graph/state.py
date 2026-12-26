from typing import TypedDict

class CallState(TypedDict):
    visit_id: int
    stage: str  # "menu", "details" or "done"
    wrong_key_count: int
    no_answer_count: int
    needs_human: bool
    reason: str
    reply: str
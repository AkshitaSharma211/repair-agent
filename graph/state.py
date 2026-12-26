from typing import TypedDict

class CallState(TypedDict, total=False):
    visit_id: int
    stage: str
    input: str
    reply: str
    reason: str
    needs_human: bool
    wrong_key_count: int
    no_answer_count: int
    details: dict
    question: str
    offer: str | None
    vague_count: int
    turns: int
    asking_reschedule: bool
    done: bool
    action: str | None
    note: str
    unanswered: list
    transcript: list
    forms: list
    held_slot: str
    offering_free: bool
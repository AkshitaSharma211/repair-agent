from typing import Literal
from pydantic import BaseModel, ConfigDict

class Extraction(BaseModel):
    model_config = ConfigDict(extra="forbid")  # no extra fields allowed

    intent: Literal["confirm", "cancel", "reschedule", "not_available",
                    "do_not_call", "question", "answer", "unclear"]
    appliance: str | None
    problem: str | None
    landmark: str | None
    preferred_slot: Literal["09-11", "11-13", "14-16", "16-18"] | None
    slot_certainty: Literal["firm", "vague", "none"]
    urgent: bool
    question: str | None
    language: Literal["hi", "en", "mixed"]

class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answered: bool
    reply: str

from types import SimpleNamespace

import pytest

import agents.detail as detail

def form(intent="answer", **fields):
    data = dict(intent=intent, problem=None, landmark=None, preferred_slot=None,
                slot_certainty="none", urgent=False, question=None)
    data.update(fields)
    return SimpleNamespace(**data, model_dump=lambda: data)

@pytest.fixture
def call(monkeypatch):
    held = []
    monkeypatch.setattr(detail, "hold_slot", lambda visit, slot: held.append(slot) or True)

    def run(*replies):  # each reply is (what the customer says, what the AI would return)
        state = {**detail.new_state(), "visit_id": 1}
        for text, result in replies:
            monkeypatch.setattr(detail, "extract", lambda _, r=result: r)
            state = detail.handle_reply(state, text)
        return state, held
    return run

basics = [("motor", form(problem="motor")), ("ATM", form(landmark="ATM"))]

def test_case3_not_home_then_cancel(call):
    s, _ = call(("I will not be home", form("not_available")), ("cancel", form("cancel")))
    assert s["action"] == "cancel"

def test_case4_maybe_holds_slot_and_goes_to_human(call):
    s, held = call(*basics, ("after lunch maybe", form(slot_certainty="vague")),
                   ("not sure", form("unclear")))
    assert s["action"] == "handoff" and held == ["14-16"]

def test_case5_full_slot_offers_others(call, monkeypatch):
    monkeypatch.setattr(detail, "free_slots", lambda visit: ["09-11", "16-18"])
    state = {**detail.new_state(), "visit_id": 1}
    monkeypatch.setattr(detail, "hold_slot", lambda visit, slot: False)
    monkeypatch.setattr(detail, "extract",
                        lambda _: form(preferred_slot="14-16", slot_certainty="firm"))
    s = detail.handle_reply(state, "2 to 4")
    assert "14-16 is full" in s["offer"] and "16-18" in s["offer"]

def test_case6_burning_smell_is_urgent(call):
    s, _ = call(("there is a burning smell", None))
    assert s["action"] == "urgent"

def test_case7_unknown_price_is_noted(call, monkeypatch):
    monkeypatch.setattr(detail, "answer_question",
                        lambda q: SimpleNamespace(answered=False, reply="Team will call."))
    s, _ = call(("how much?", form("question", question="repair cost?")))
    assert s["unanswered"] == ["repair cost?"] and not s["done"]

def test_case8_do_not_call(call):
    s, _ = call(("do not call me again", form("do_not_call")))
    assert s["action"] == "do_not_call"
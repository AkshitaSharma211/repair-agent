from agents.calling import handle_key

def new_state():
    return dict(visit_id=1, stage="menu", wrong_key_count=0,
                no_answer_count=0, needs_human=False, reason="", reply="")

def test_wrong_key_three_times_goes_to_human():
    s = new_state()
    for _ in range(3):
        s, outcome = handle_key(s, "7")
    assert outcome == "wrong_key"
    assert s["needs_human"]

def test_no_answer_retries_twice_and_never_cancels():
    s = new_state()
    for _ in range(3):
        s, outcome = handle_key(s, None)
        assert outcome == "no_answer"
    assert s["needs_human"]
from graph.state import CallState

MENU = "Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule."

def handle_key(state: CallState, key: str | None):
    s = dict(state)  # copy, so the old state is not changed

    if key is None:  # no answer
        outcome = "no_answer"
        s["no_answer_count"] += 1
        if s["no_answer_count"] >= 3:  # first call + 2 retries
            s.update(stage="done", needs_human=True, reason="no answer", reply="")
        else:
            s["reply"] = ""
    elif key == "1":
        outcome = "confirm"
        s.update(stage="details", reply="Thank you, your visit is confirmed. What is the problem with your appliance?")
    elif key == "2":
        outcome = "cancel"
        s.update(stage="done", reply="Your visit is cancelled.")
    elif key == "3":
        outcome = "reschedule"
        s.update(stage="details", reply="Sure. Which time slot would you prefer?")
    else:
        outcome = "wrong_key"
        s["wrong_key_count"] += 1
        if s["wrong_key_count"] >= 3:
            s.update(stage="done", needs_human=True, reason="wrong key 3 times",
                     reply="Our team will call you.")
        else:
            s["reply"] = "Invalid key. " + MENU

    return s, outcome
from agents.detail import extract, update_details, next_question
from agents.safety import check_danger, ELECTRIC_MESSAGE
from db.postgres import can_call, set_do_not_call, add_handoff, cancel_visit

visit_id = int(input("Visit id (1-10): "))
if not can_call(visit_id):
    raise SystemExit("Do not call this customer (or visit not found).")

details = {}
vague_count = 0
offer = None  # the two slots we offer after a "maybe"

for turn in range(6):  # never ask forever
    question = next_question(details)
    if question is None:
        break
    if offer and "time" in question:
        question = offer
    reply = input(question + "\n> ")

    warning = check_danger(reply)
    if warning:
        print(warning)
        break

    form = extract(f"Question asked: {question}\nCustomer reply: {reply}")

    if form and form.intent == "not_available":
        question = "Would you like to reschedule or cancel?"
        reply = input(question + "\n> ")
        warning = check_danger(reply)
        if warning:
            print(warning)
            break
        form = extract(f"Question asked: {question}\nCustomer reply: {reply}")
        if form and form.intent not in ("reschedule", "cancel", "do_not_call"):
            add_handoff(visit_id, "not home, reschedule or cancel unclear")
            print("Our team will call you.")
            break
        if form and form.intent == "reschedule":
            details.pop("preferred_slot", None)  # forget the old time

    if form is None:
        print("Our team will call you.")
        break
    if form.intent == "do_not_call":
        set_do_not_call(visit_id)
        print("Sorry for the trouble. We will not call you again.")
        break
    if form.intent == "cancel":
        cancel_visit(visit_id)
        print("Your visit is cancelled.")
        break
    if form.urgent:
        print(ELECTRIC_MESSAGE)
        break
    details = update_details(details, form)

    if "preferred_slot" not in details and (question == offer or form.slot_certainty == "vague"):
        vague_count += 1
        if vague_count == 2:
            add_handoff(visit_id, "preferred time not clear")
            print("Our team will call you to fix the time.")
            break
        morning = form.preferred_slot in ("09-11", "11-13")
        offer = "Which time is better: " + ("09-11 or 11-13?" if morning else "14-16 or 16-18?")

print("Collected:", details)
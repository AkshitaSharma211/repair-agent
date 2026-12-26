from agents.detail import extract, update_details, next_question
from agents.safety import check_danger, ELECTRIC_MESSAGE
from db.postgres import can_call, set_do_not_call

visit_id = int(input("Visit id (1-10): "))
if not can_call(visit_id):
    raise SystemExit("Do not call this customer (or visit not found).")

details = {}
for turn in range(6):  # never ask forever
    question = next_question(details)
    if question is None:
        break
    reply = input(question + "\n> ")

    warning = check_danger(reply)
    if warning:
        print(warning)
        break

    form = extract(f"Question asked: {question}\nCustomer reply: {reply}")
    if form is None:
        print("Our team will call you.")
        break
    if form.intent == "do_not_call":
        set_do_not_call(visit_id)
        print("Sorry for the trouble. We will not call you again.")
        break
    if form.urgent:
        print(ELECTRIC_MESSAGE)
        break
    details = update_details(details, form)

print("Collected:", details)
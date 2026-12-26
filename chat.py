from agents.detail import extract, update_details, next_question
from agents.safety import check_danger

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
    if form is None or form.urgent:
        print("Our team will call you.")
        break
    details = update_details(details, form)

print("Collected:", details)
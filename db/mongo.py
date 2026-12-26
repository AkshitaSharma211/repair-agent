import os
from datetime import date

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
db = MongoClient(os.environ["MONGO_URL"]).repair

def save_call(visit_id, state):
    key = {"visit_id": visit_id, "call_date": date.today().isoformat()}  # no duplicates
    to_human = state["action"] in ("handoff", "urgent", "do_not_call") or bool(state.get("unanswered"))
    documents = {
        "transcripts": {"turns": state.get("transcript", []), "last_message": state["reply"]},
        "extractions": {"forms": state.get("forms", []), "details": state["details"]},
        "decision_logs": {"decision": state["action"] or "collected", "reason": state["reason"],
                          "unanswered": state.get("unanswered", []), "sent_to_human": to_human},
    }
    for name, document in documents.items():
        db[name].replace_one(key, {**key, **document}, upsert=True)
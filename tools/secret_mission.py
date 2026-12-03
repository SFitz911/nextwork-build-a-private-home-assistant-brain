#!/usr/bin/env python3
"""Secret mission: a custom sentence automation. Saying/typing "make the workshop private" toggles Workshop Light
and Assist answers "Workshop mode changed". Created through the automation editor's config API."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__)); import ha
ENT = "input_boolean.workshop_light"
ha.rest("POST", "/api/config/automation/config/private_workshop_command", {
    "id": "private_workshop_command", "alias": "Private Workshop Command", "description": "Custom Assist sentence (secret mission)",
    "triggers": [{"trigger": "conversation", "command": ["make the workshop private"]}],
    "conditions": [],
    "actions": [{"action": "input_boolean.toggle", "target": {"entity_id": ENT}},
                {"set_conversation_response": "Workshop mode changed"}],
    "mode": "single"})
time.sleep(3)
out = []
for _ in range(2):
    before = ha.rest("GET", f"/api/states/{ENT}")["state"]
    r = ha.rest("POST", "/api/conversation/process", {"text": "make the workshop private", "language": "en"})
    time.sleep(1.5)
    out.append({"typed": "make the workshop private", "state_before": before, "state_after": ha.rest("GET", f"/api/states/{ENT}")["state"],
                "assist_reply": r["response"]["speech"]["plain"]["speech"]})
print(json.dumps(out, indent=1))
sys.exit(0 if all(o["state_before"] != o["state_after"] and o["assist_reply"] == "Workshop mode changed" for o in out) else 1)

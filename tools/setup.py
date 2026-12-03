#!/usr/bin/env python3
"""Step 'Create Your First Controllable Device' + 'Identify the Missing Voice Engines', done through the same
APIs the HA web UI calls: onboarding with a local owner account (random password saved only in ~/.nw-ha),
a Toggle helper 'Workshop Light' exposed to Assist, a dashboard card, and a typed Assist command."""
import json, os, secrets, sys, time, requests
sys.path.insert(0, os.path.dirname(__file__)); import ha
S, URL = ha.S, ha.URL
out = {}
if not os.path.exists(os.path.join(S, ".token")):
    cid = URL + "/"
    pw = secrets.token_urlsafe(18)
    r = requests.post(URL + "/api/onboarding/users", json={"client_id": cid, "name": "Workshop Owner", "username": "owner", "password": pw, "language": "en"}, timeout=60)
    r.raise_for_status(); code = r.json()["auth_code"]
    with open(os.path.join(S, ".owner"), "w") as f: f.write(f"username=owner\npassword={pw}\n")
    os.chmod(os.path.join(S, ".owner"), 0o600)
    tok = requests.post(URL + "/auth/token", data={"grant_type": "authorization_code", "code": code, "client_id": cid}, timeout=60).json()["access_token"]
    H = {"Authorization": f"Bearer {tok}"}
    for path, body in (("/api/onboarding/core_config", {}), ("/api/onboarding/analytics", {}), ("/api/onboarding/integration", {"client_id": cid, "redirect_uri": cid + "?auth_callback=1"})):
        requests.post(URL + path, json=body, headers=H, timeout=60)
    ll = ha.WS(tok).call("auth/long_lived_access_token", client_name="nextwork-setup", lifespan=30)
    with open(os.path.join(S, ".token"), "w") as f: f.write(ll)
    os.chmod(os.path.join(S, ".token"), 0o600)
    out["onboarding"] = "local owner account created (credentials kept in ~/.nw-ha, not in the repo); onboarding finished"
ws = ha.WS()
helpers = {h["name"]: h for h in ws.call("input_boolean/list")}
if "Workshop Light" not in helpers:
    ws.call("input_boolean/create", name="Workshop Light", icon="mdi:lightbulb")
ent = "input_boolean.workshop_light"
time.sleep(1)
ws.call("homeassistant/expose_entity", assistants=["conversation"], entity_ids=[ent], should_expose=True)
exposed = ws.call("homeassistant/expose_entity/list")["exposed_entities"].get(ent, {})
out["helper"] = {"entity_id": ent, "exposed_to_assist": exposed.get("conversation", False)}
ws.call("lovelace/config/save", config={"title": "Home", "views": [{"title": "Workshop", "path": "workshop",
        "cards": [{"type": "entities", "title": "Workshop", "entities": [ent]}, {"type": "tile", "entity": ent}]}]})
out["dashboard"] = "took control of the default dashboard and added Workshop Light (entities + tile cards)"
before = ha.rest("GET", f"/api/states/{ent}")["state"]
r = ha.rest("POST", "/api/conversation/process", {"text": "turn on Workshop Light", "language": "en"})
time.sleep(1)
after = ha.rest("GET", f"/api/states/{ent}")["state"]
out["typed_assist"] = {"command": "turn on Workshop Light", "state_before": before, "state_after": after,
                       "assist_reply": r["response"]["speech"]["plain"]["speech"], "response_type": r["response"]["response_type"]}
# Identify the missing voice engines (before any Wyoming service is added)
out["voice_engines_before"] = {
    "pipelines": [{k: p.get(k) for k in ("name", "conversation_engine", "stt_engine", "tts_engine")} for p in ws.call("assist_pipeline/pipeline/list")["pipelines"]],
    "stt_providers": [p["engine_id"] for p in ws.call("stt/engine/list")["providers"]],
    "tts_providers": [p["engine_id"] for p in ws.call("tts/engine/list")["providers"]]}
print(json.dumps(out, indent=1))

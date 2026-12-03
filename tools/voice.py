#!/usr/bin/env python3
"""Step 'Build the Local Assist Pipeline': add Speech-to-Phrase and Piper through the Wyoming integration, create
the Private Echo pipeline (Home Assistant conversation agent + Speech-to-Phrase STT + Piper TTS), then run it:
1) the guide's Debug text run ("turn off Workshop Light"), 2) a full spoken run: Piper speaks the command, the
audio is streamed into Speech-to-Phrase, and the pipeline acts on what it heard."""
import json, os, sys, time, io, wave, subprocess, requests
sys.path.insert(0, os.path.dirname(__file__)); import ha
ws = ha.WS(); out = {}
ENT = "input_boolean.workshop_light"
titles = {e["title"] for e in ha.rest("GET", "/api/config/config_entries/entry") if e["domain"] == "wyoming"}
for host, title in (("nw-stp", "speech-to-phrase"), ("nw-piper", "piper")):
    if title in titles: continue   # already added
    f = ha.rest("POST", "/api/config/config_entries/flow", {"handler": "wyoming", "show_advanced_options": False})
    r = ha.rest("POST", f"/api/config/config_entries/flow/{f['flow_id']}", {"host": host, "port": 10300 if host == "nw-stp" else 10200})
    out.setdefault("wyoming_added", []).append({"host": host, "result": r.get("type"), "title": r.get("title")})
time.sleep(3)
stt = [p["engine_id"] for p in ws.call("stt/engine/list")["providers"]]
tts = [p["engine_id"] for p in ws.call("tts/engine/list")["providers"]]
out["stt_providers"], out["tts_providers"] = stt, tts
stt_id = next(e for e in stt if "speech" in e or "phrase" in e)
tts_id = next(e for e in tts if "piper" in e)
pipes = {p["name"]: p for p in ws.call("assist_pipeline/pipeline/list")["pipelines"]}
cfg = dict(name="Private Echo", language="en", conversation_engine="conversation.home_assistant", conversation_language="en",
           stt_engine=stt_id, stt_language="en", tts_engine=tts_id, tts_language="en_US", tts_voice="en_US-lessac-medium",
           wake_word_entity=None, wake_word_id=None)
pipe = (ws.call("assist_pipeline/pipeline/update", pipeline_id=pipes["Private Echo"]["id"], **cfg) if "Private Echo" in pipes
        else ws.call("assist_pipeline/pipeline/create", **cfg))
out["pipeline"] = {k: pipe.get(k) for k in ("name", "conversation_engine", "stt_engine", "tts_engine", "tts_voice")}
def summarize(events):
    s = {"stages": [e["type"] for e in events]}
    for e in events:
        d = e.get("data") or {}
        if e["type"] == "stt-end": s["heard"] = d["stt_output"]["text"]
        if e["type"] == "intent-end": s["reply"] = d["intent_output"]["response"]["speech"]["plain"]["speech"]
        if e["type"] == "tts-end": s["tts_audio"] = d["tts_output"].get("url")
        if e["type"] == "error": s["error"] = d
    return s
# 1) Debug text run
ha.rest("POST", "/api/services/input_boolean/turn_on", {"entity_id": ENT})
ev = ws.run_pipeline(start_stage="intent", end_stage="tts", input={"text": "turn off Workshop Light"}, pipeline=pipe["id"])
time.sleep(1)
out["debug_text_run"] = {**summarize(ev), "state_after": ha.rest("GET", f"/api/states/{ENT}")["state"]}
# Save the Piper reply audio
url = out["debug_text_run"].get("tts_audio")
if url:
    a = requests.get(ha.URL + url, timeout=60); open("docs/private-echo-reply.mp3", "wb").write(a.content)
    out["debug_text_run"]["tts_audio_bytes"] = len(a.content)
# 2) Spoken run: Piper says the command -> 16 kHz mono PCM -> Speech-to-Phrase -> intent -> Piper reply
ha.rest("POST", "/api/services/input_boolean/turn_on", {"entity_id": ENT})
spoken = ha.rest("POST", "/api/tts_get_url", {"engine_id": tts_id, "message": "turn off workshop light", "language": "en_US", "options": {"voice": "en_US-lessac-medium"}})
mp3 = requests.get(ha.URL + spoken["path"], timeout=60).content
pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "-", "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], input=mp3, capture_output=True, check=True).stdout
pcm = b"\0" * 16000 + pcm + b"\0" * 32000   # a little silence either side, like a real microphone
ev = ws.run_pipeline(audio=pcm, start_stage="stt", end_stage="tts", input={"sample_rate": 16000}, pipeline=pipe["id"])
time.sleep(1)
out["spoken_run"] = {"spoken_by": "Piper (synthetic voice standing in for a microphone)", "audio_seconds": round(len(pcm) / 32000, 2),
                     **summarize(ev), "state_after": ha.rest("GET", f"/api/states/{ENT}")["state"]}
print(json.dumps(out, indent=1))

"""Tiny Home Assistant client (REST + websocket). Reads the URL and long-lived token from $NW_HA_STATE (~/.nw-ha)."""
import json, os, itertools, requests, websocket
S = os.environ.get("NW_HA_STATE", os.path.expanduser("~/.nw-ha"))
URL = f"http://127.0.0.1:{open(os.path.join(S, '.port')).read().strip()}"
def token(): return open(os.path.join(S, ".token")).read().strip()
def rest(method, path, body=None, tok=None):
    r = requests.request(method, URL + path, json=body, headers={"Authorization": f"Bearer {tok or token()}"}, timeout=120)
    r.raise_for_status(); return r.json() if r.content else None
class WS:
    def __init__(self, tok=None):
        self.ws = websocket.create_connection(URL.replace("http", "ws") + "/api/websocket", timeout=120)
        assert json.loads(self.ws.recv())["type"] == "auth_required"
        self.ws.send(json.dumps({"type": "auth", "access_token": tok or token()}))
        assert json.loads(self.ws.recv())["type"] == "auth_ok", "websocket auth failed"
        self.ids = itertools.count(1)
    def call(self, type_, **kw):
        i = next(self.ids); self.ws.send(json.dumps({"id": i, "type": type_, **kw}))
        while True:
            m = json.loads(self.ws.recv())
            if m.get("id") == i and m["type"] == "result":
                if not m["success"]: raise RuntimeError(f"{type_}: {m.get('error')}")
                return m["result"]
    def run_pipeline(self, audio=None, **kw):
        """assist_pipeline/run; returns the list of events. With audio (16 kHz 16-bit mono PCM) it streams it to STT."""
        i = next(self.ids); self.ws.send(json.dumps({"id": i, "type": "assist_pipeline/run", **kw}))
        events = []
        while True:
            m = json.loads(self.ws.recv())
            if m.get("id") != i: continue
            if m["type"] == "result":
                if not m["success"]: raise RuntimeError(m.get("error"))
                continue
            e = m["event"]; events.append(e)
            if e["type"] == "run-start" and audio is not None:
                h = e["data"]["runner_data"]["stt_binary_handler_id"]
                for k in range(0, len(audio), 3200): self.ws.send_binary(bytes([h]) + audio[k:k + 3200])
                self.ws.send_binary(bytes([h]))
            if e["type"] in ("run-end", "error"): return events

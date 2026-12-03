#!/usr/bin/env python3
"""'Create the Echo Safety Brief': the guide pastes the device page's Requirements + USB access excerpts into
Claude Chat with a fixed safety prompt. Here a local model (Ollama) gets the same excerpts and the exact prompt."""
import json, os, time, urllib.request
ex = open("docs/source-excerpts.md").read().split("\n", 4)[-1]
PROMPT = "Explain each requirement in plain language. Separate read-only checks from actions that can write to the Echo. List every point where I must stop instead of guessing. Do not tell me to run any command."
url = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11500"); model = os.environ.get("MODEL", "qwen2.5:3b")
t = time.time()
body = json.dumps({"model": model, "messages": [{"role": "user", "content": ex + "\n\n" + PROMPT}], "stream": False,
                   "options": {"num_predict": 900, "temperature": 0.2, "num_thread": 4, "num_ctx": 8192}}).encode()
r = json.load(urllib.request.urlopen(urllib.request.Request(url + "/api/chat", body, {"Content-Type": "application/json"}), timeout=2400))
open("docs/claude-chat-draft.md", "w").write(f"# Safety draft from the chat model\n\n_Local model {model} via Ollama ({time.time() - t:.0f}s), standing in for Claude Chat. Input: the two excerpts in `source-excerpts.md` plus the guide's exact prompt:_\n\n> {PROMPT}\n\n---\n\n" + r["message"]["content"].strip() + "\n")
print("wrote docs/claude-chat-draft.md")

#!/usr/bin/env bash
# Local stand-in for the guide's Home Assistant OS VM + its Speech-to-Phrase and Piper apps:
# Home Assistant Container + the same two Wyoming services as separate containers (HA Container has no app store).
# All state (config, owner credentials) lives in $NW_HA_STATE (default ~/.nw-ha), outside the repo.
set -euo pipefail
S=${NW_HA_STATE:-$HOME/.nw-ha}; mkdir -p "$S"/{config,piper,stp-models,stp-train}
HA_PORT=${HA_PORT:-$(cat "$S/.port" 2>/dev/null || echo 8123)}; echo "$HA_PORT" > "$S/.port"
docker stop -t 60 nw-ha >/dev/null 2>&1 || true   # graceful: HA writes helper/dashboard storage on shutdown
docker rm -f nw-ha nw-piper nw-stp >/dev/null 2>&1 || true
docker network inspect nw-ha-net >/dev/null 2>&1 || docker network create nw-ha-net >/dev/null
docker run -d --name nw-piper --network nw-ha-net -v "$S/piper:/data" rhasspy/wyoming-piper --voice en_US-lessac-medium >/dev/null
if [ -s "$S/.token" ]; then   # speech-to-phrase trains on the entities HA exposes to Assist, so it needs an HA token
  docker run -d --name nw-stp --restart on-failure --network nw-ha-net -v "$S/stp-models:/models" -v "$S/stp-train:/train" \
    rhasspy/wyoming-speech-to-phrase --hass-websocket-uri ws://nw-ha:8123/api/websocket --hass-token "$(cat "$S/.token")" --retrain-on-start >/dev/null
else echo "speech-to-phrase starts after onboarding (run tools/setup.py, then ./up.sh again)"; fi
docker run -d --name nw-ha --network nw-ha-net -p 127.0.0.1:$HA_PORT:8123 -e TZ=America/Chicago \
  -v "$S/config:/config" ghcr.io/home-assistant/home-assistant:stable >/dev/null
for i in $(seq 1 120); do curl -sf -o /dev/null http://127.0.0.1:$HA_PORT/manifest.json && { echo "Home Assistant up on 127.0.0.1:$HA_PORT"; exit 0; }; sleep 2; done
docker logs --tail 30 nw-ha; exit 1

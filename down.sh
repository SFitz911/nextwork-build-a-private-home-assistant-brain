#!/usr/bin/env bash
# Guide's clean-up: shut everything down. Add --purge to delete all local state (the "remove the VM" option).
docker stop -t 60 nw-ha 2>/dev/null; docker rm -f nw-ha nw-piper nw-stp
docker network rm nw-ha-net 2>/dev/null || true
[ "${1:-}" = "--purge" ] && sudo rm -rf "${NW_HA_STATE:-$HOME/.nw-ha}" && echo purged

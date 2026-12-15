#!/usr/bin/env bash
# Resume the geoaddr Claude Code session.
cd "$(dirname "$0")/.." && exec claude --resume 59ff7fb7-5e03-4fba-9c3e-5eadb6b444b5 "$@"

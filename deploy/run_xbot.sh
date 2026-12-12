#!/usr/bin/env bash
# Alle 5 Minuten: fälligen Post schreiben und veröffentlichen (xbot.cli tick).
# Eigene Sperre – läuft unabhängig vom Ghostwriter-Versand.
set -euo pipefail
cd /opt/ghostwriter
exec 8>/run/xbot.lock
flock -n 8 || exit 0      # vorheriger Lauf noch nicht fertig → diesmal auslassen
exec .venv/bin/python -m xbot.cli tick

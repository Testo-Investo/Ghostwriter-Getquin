#!/usr/bin/env bash
# Einrichtung Testo Investor (X-Bot) auf dem Ghostwriter-Server. Als root:
#   bash /opt/ghostwriter/deploy/install_xbot.sh
# Fragt die Schlüssel unsichtbar ab → /opt/ghostwriter/xbot.env (chmod 600). Nichts davon in Chat oder Repo.
# Startet im PROBEBETRIEB (XBOT_LIVE=0): Texte werden geschrieben, aber nicht gepostet.
set -euo pipefail
APP=/opt/ghostwriter
cd "$APP"
git pull -q --ff-only
.venv/bin/pip install -q -r requirements.txt

if [ ! -f xbot.env ]; then
  echo "== Schlüssel (Eingabe unsichtbar, Enter = später nachtragen)"
  read -rsp "Anthropic API-Key: " A; echo
  read -rsp "X API Key (Consumer Key): " K; echo
  read -rsp "X API Key Secret: " KS; echo
  read -rsp "X Access Token (Konto Testo Investor, Lesen+Schreiben): " T; echo
  read -rsp "X Access Token Secret: " TS; echo
  read -rsp "X Bearer Token (für Kommentar-Entwürfe): " B; echo
  umask 077
  cat > xbot.env <<ENV
ANTHROPIC_API_KEY=$A
X_API_KEY=$K
X_API_SECRET=$KS
X_ACCESS_TOKEN=$T
X_ACCESS_SECRET=$TS
X_BEARER_TOKEN=$B
XBOT_LIVE=0
ENV
  chmod 600 xbot.env
fi

cp deploy/xbot.service deploy/xbot.timer /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now xbot.timer
echo
echo "Fertig. Läuft im Probebetrieb. Test:  .venv/bin/python -m xbot.cli probe 5"
echo "Live schalten:  sed -i 's/^XBOT_LIVE=0/XBOT_LIVE=1/' xbot.env"

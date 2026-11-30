#!/usr/bin/env bash
set -euo pipefail

# DuckDNS Dynamic DNS Updater (₹0 Free Forever)
# Cron example (every 5 minutes):
# */5 * * * * DUCKDNS_DOMAIN=campus-food DUCKDNS_TOKEN=your-token /opt/campus-food/duckdns-update.sh >/dev/null 2>&1

DUCKDNS_DOMAIN="${DUCKDNS_DOMAIN:?Set DUCKDNS_DOMAIN (subdomain only, without .duckdns.org)}"
DUCKDNS_TOKEN="${DUCKDNS_TOKEN:?Set DUCKDNS_TOKEN}"

RESPONSE=$(curl -fsS "https://www.duckdns.org/update?domains=${DUCKDNS_DOMAIN}&token=${DUCKDNS_TOKEN}&ip=")
echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] DuckDNS update for ${DUCKDNS_DOMAIN}.duckdns.org -> ${RESPONSE}"

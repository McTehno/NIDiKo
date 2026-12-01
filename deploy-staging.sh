#!/usr/bin/env bash
set -euo pipefail

cd /var/www/psi-up

echo "Pull latest main..."
git fetch origin main
git reset --hard origin/main

echo "Build Docker images without cache..."
docker compose -f docker-compose.prod.yml build --no-cache --pull

echo "Restart containers..."
docker compose -f docker-compose.prod.yml up -d --force-recreate --remove-orphans

echo "Cleanup old Docker layers..."
docker image prune -f

echo "Staging deploy finished."

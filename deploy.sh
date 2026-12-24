#!/usr/bin/env bash
# Run the application and its database in two containers.
# Usage: ./deploy.sh <image> <port>
set -euo pipefail
image=$1 port=$2

docker network inspect notice-net >/dev/null 2>&1 || docker network create notice-net

# The password is made once and kept with the database, outside Git.
if ! docker inspect notice-db >/dev/null 2>&1; then
  docker run -d --name notice-db --network notice-net --restart unless-stopped \
    -e POSTGRES_DB=notices -e POSTGRES_USER=notices \
    -e POSTGRES_PASSWORD="$(openssl rand -hex 16)" \
    -v notice-db-data:/var/lib/postgresql/data postgres:16-alpine
fi
docker start notice-db >/dev/null
password=$(docker exec notice-db printenv POSTGRES_PASSWORD)
for _ in $(seq 30); do
  docker exec notice-db pg_isready -q -h 127.0.0.1 -U notices && break
  sleep 1
done

docker rm -f notice-web >/dev/null 2>&1 || true
PGPASSWORD=$password docker run -d --name notice-web --network notice-net --restart unless-stopped \
  -e PGHOST=notice-db -e PGDATABASE=notices -e PGUSER=notices -e PGPASSWORD \
  -p "$port:5000" "$image"

curl -fsS --retry 20 --retry-delay 1 --retry-all-errors "http://localhost:$port/healthz"
echo "Deployed $image on port $port"
docker ps --filter name=notice- --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'

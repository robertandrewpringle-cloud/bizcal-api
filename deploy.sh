#!/bin/bash
set -e

DOMAIN=${DOMAIN:-"bizcalapi.com"}
EMAIL=${EMAIL:-"your@email.com"}

echo "==> Installing dependencies"
apt-get update -q
apt-get install -y -q docker-compose

# Install Docker CE if docker not available
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com | sh
fi

echo "==> Cloning repo"
if [ ! -d "/opt/bizcal" ]; then
    git clone https://github.com/robertandrewpringle-cloud/bizcal-api /opt/bizcal
fi
cd /opt/bizcal

echo "==> Pulling latest"
git pull

echo "==> Patching nginx domain"
sed -i "s/DOMAIN_PLACEHOLDER/${DOMAIN}/g" docker/nginx.conf

echo "==> Starting HTTP only (for certbot)"
docker-compose up -d nginx

echo "==> Obtaining SSL certificate"
snap install --classic certbot 2>/dev/null || true
certbot certonly --webroot -w /var/www/certbot -d "${DOMAIN}" --email "${EMAIL}" --agree-tos --non-interactive

echo "==> Starting full stack"
docker-compose up -d --build

echo "==> Done. Verify at: curl https://${DOMAIN}/health"

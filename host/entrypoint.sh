#!/bin/sh
set -eu
: "${DEPLOY_PASSWORD:?Set DEPLOY_PASSWORD}"
printf 'deploy:%s\n' "$DEPLOY_PASSWORD" | chpasswd
unset DEPLOY_PASSWORD
ssh-keygen -A
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf

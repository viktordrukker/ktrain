# Static build of ktrain v2 served by Caddy. Build dist first (npm run build), then:
#   docker build -f deploy/Dockerfile -t ktrain-v2:<tag> .
FROM caddy:2.11.9
COPY deploy/Caddyfile /etc/caddy/Caddyfile
COPY dist /srv
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://127.0.0.1:3000/healthz || exit 1

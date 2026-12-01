# Solo Node y pnpm: el código y node_modules llegan montados (compose.yaml)
FROM node:24-alpine

RUN corepack enable
# El volumen de node_modules hereda este dueño la primera vez
RUN mkdir -p /repo/frontend/node_modules && chown -R 1000:1000 /repo

EXPOSE 5173

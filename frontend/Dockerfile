# Solo Node y pnpm: el código y node_modules llegan montados (compose.yaml)
FROM node:26-alpine

# Node 25 en adelante ya no trae corepack: pnpm se instala aparte, con la versión de package.json
RUN npm install -g pnpm@12.25.1 && npm cache clean --force
# El volumen de node_modules hereda este dueño la primera vez
RUN mkdir -p /repo/frontend/node_modules && chown -R 1000:1000 /repo

EXPOSE 5173

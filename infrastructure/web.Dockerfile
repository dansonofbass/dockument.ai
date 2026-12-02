FROM node:24-alpine AS build
WORKDIR /app
COPY apps/web/package*.json ./
RUN npm ci
COPY apps/web/ ./
RUN npm run build
FROM node:24-alpine
WORKDIR /app
COPY --from=build /app/out ./out
COPY scripts/serve.mjs ./serve.mjs
USER node
CMD ["node", "serve.mjs", "out", "3000", "0.0.0.0"]

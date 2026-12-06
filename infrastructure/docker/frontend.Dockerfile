# Next.js frontend. Build from the repository root:
#   docker build -f infrastructure/docker/frontend.Dockerfile \
#     --build-arg NEXT_PUBLIC_API_URL=https://api.example.com -t creatorpilot-web .
FROM node:22-alpine AS deps
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund

FROM node:22-alpine AS build
WORKDIR /web
ARG NEXT_PUBLIC_API_URL=""
ARG NEXT_PUBLIC_AUTH_ENABLED="false"
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL \
    NEXT_PUBLIC_AUTH_ENABLED=$NEXT_PUBLIC_AUTH_ENABLED \
    NEXT_TELEMETRY_DISABLED=1
COPY --from=deps /web/node_modules ./node_modules
COPY frontend ./
RUN npm run build

FROM node:22-alpine AS run
WORKDIR /web
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 PORT=3000
RUN addgroup -S app && adduser -S app -G app
COPY --from=build --chown=app:app /web/.next ./.next
COPY --from=build --chown=app:app /web/public ./public
COPY --from=build --chown=app:app /web/node_modules ./node_modules
COPY --from=build --chown=app:app /web/package.json ./package.json
USER app
EXPOSE 3000
CMD ["npx", "next", "start", "-p", "3000"]

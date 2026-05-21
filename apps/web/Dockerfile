FROM node:20-bookworm-slim AS deps

WORKDIR /app

COPY package.json package-lock.json ./
COPY apps/web/package.json ./apps/web/package.json
COPY packages/contracts/package.json ./packages/contracts/package.json
COPY scripts/copy-next-swc-wasm.mjs ./scripts/copy-next-swc-wasm.mjs

RUN npm ci


FROM node:20-bookworm-slim AS builder

WORKDIR /app

COPY --from=deps /app/node_modules ./node_modules
COPY --from=deps /app/package.json ./package.json
COPY --from=deps /app/package-lock.json ./package-lock.json
COPY --from=deps /app/apps/web/package.json ./apps/web/package.json
COPY --from=deps /app/packages/contracts/package.json ./packages/contracts/package.json
COPY --from=deps /app/scripts/copy-next-swc-wasm.mjs ./scripts/copy-next-swc-wasm.mjs

COPY apps/web ./apps/web
COPY packages/contracts ./packages/contracts
COPY scripts ./scripts

ARG NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
ARG DENKOGE_JWT_SECRET=denkoge-dev-secret-change-in-production

ENV NEXT_PUBLIC_API_BASE_URL=${NEXT_PUBLIC_API_BASE_URL}
ENV DENKOGE_JWT_SECRET=${DENKOGE_JWT_SECRET}
ENV NODE_ENV=production

RUN npm run build --workspace @denkoge/web


FROM node:20-bookworm-slim AS runner

WORKDIR /app

ENV NODE_ENV=production
ENV PORT=3000

COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/package.json ./package.json
COPY --from=builder /app/package-lock.json ./package-lock.json
COPY --from=builder /app/apps/web ./apps/web
COPY --from=builder /app/packages/contracts ./packages/contracts

EXPOSE 3000

CMD ["npm", "run", "start", "--workspace", "@denkoge/web", "--", "--hostname", "0.0.0.0", "--port", "3000"]

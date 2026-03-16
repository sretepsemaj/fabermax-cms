FROM node:20-alpine AS dev

WORKDIR /app

COPY package.json package-lock.json /app/
RUN npm ci

EXPOSE 3000

CMD ["npm", "run", "dev"]


FROM node:20-alpine AS build

WORKDIR /app

COPY package.json package-lock.json /app/
RUN npm ci

COPY . /app/
RUN npm run build


FROM node:20-alpine

WORKDIR /app

ENV NODE_ENV=production
ENV HOST=0.0.0.0
ENV PORT=3000

COPY --from=build /app/package.json ./package.json
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist

EXPOSE 3000

CMD ["node", "./dist/server/entry.mjs"]
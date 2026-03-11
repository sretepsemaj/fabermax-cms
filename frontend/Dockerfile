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


FROM nginx:alpine

COPY --from=build /app/dist /usr/share/nginx/html

RUN rm -f /etc/nginx/conf.d/default.conf \
  && printf '%s\n' \
    'server {' \
    '  listen 3000;' \
    '  server_name _;' \
    '  client_max_body_size 50m;' \
    '  root /usr/share/nginx/html;' \
    '  index index.html;' \
    '  location /api/ { proxy_pass http://backend:4000; proxy_set_header Host $host; proxy_set_header X-Real-IP $remote_addr; }' \
    '  location /media/ { proxy_pass http://backend:4000; proxy_set_header Host $host; proxy_set_header X-Real-IP $remote_addr; }' \
    '  location / { try_files $uri $uri/ /index.html; }' \
    '}' \
  > /etc/nginx/conf.d/default.conf

EXPOSE 3000

CMD ["nginx", "-g", "daemon off;"]

FROM node:20-alpine
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1

# copy package manifests first for better layer caching
COPY package.json package-lock.json* ./
# If no lockfile is present, fall back to npm install
# Comment ONE of the following two RUN lines depending on your workflow:

# 1) With lockfile (deterministic builds)
# RUN npm ci

# 2) Without lockfile (quick start)
RUN npm install --no-audit --no-fund

# then copy the rest
COPY . .
EXPOSE 3000
CMD ["npm", "run", "dev"]
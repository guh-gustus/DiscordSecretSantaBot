# https://docs.astral.sh/uv/guides/integration/docker/#installing-uv

FROM ghcr.io/astral-sh/uv:alpine

# Copy the project into the image
COPY . /app

# Disable development dependencies & enable bytecode compilation
ENV UV_NO_DEV=1 \
    UV_COMPILE_BYTECODE=1

# Sync the project into a new environment, asserting the lockfile is up to date
WORKDIR /app
RUN uv sync --locked
RUN mkdir --parents /app/data/logs /app/data/storage

CMD ["uv", "run", "santa-bot"]
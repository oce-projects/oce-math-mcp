# The server in a container, over stdio:
#   docker build -t oce-math-mcp .
#   docker run -i --rm --network none oce-math-mcp
# Lean 4 is not inside: lean_check answers that it is missing, everything else works.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock README.md LICENSE NOTICE VERSION ./
COPY src ./src
RUN uv sync --frozen --no-dev --no-editable --compile-bytecode --no-cache \
    && useradd --create-home oce

USER oce
ENV PATH="/app/.venv/bin:$PATH" OCE_MATH_TOOLSET=auto
ENTRYPOINT ["oce-math-mcp"]

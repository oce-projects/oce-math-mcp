# Test image of oce-math-mcp for an automated coding pipeline that runs the tests in Docker.
# Version in the LABEL below; changelog in the repository CHANGELOG.md.
# Built by build.sh, which takes only this folder from git (the context is not the whole repository).
#
# Why: the tests need Python >= 3.12 and the pinned dependencies of uv.lock. They run with
# --network=none, so every dependency is installed at build time.
# requirements-test.txt: `uv export --frozen --no-hashes --no-emit-project --group dev`.
# The package itself is not installed: run the tests from the repository with PYTHONPATH=src.
FROM python:3.12-slim-bookworm
LABEL oce.math.test-image.version="1.0.0"

RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements-test.txt /tmp/requirements-test.txt
RUN pip install --no-cache-dir --root-user-action=ignore --disable-pip-version-check \
        -r /tmp/requirements-test.txt \
    && rm /tmp/requirements-test.txt

WORKDIR /work

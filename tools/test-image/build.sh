#!/bin/sh
# Builds the test image of oce-math-mcp (for a pipeline that runs the tests in Docker).
# Version 1.0.0; changelog in the repository CHANGELOG.md.
#
# Usage: sh tools/test-image/build.sh [rev]
#   rev = commit or branch that gives the Dockerfile and the pinned requirements (default: main).
#   The repository comes from OCE_MATH_REPO (default: the repository that contains this script).
# The image name is oce-math-test:<version>, version read from the Dockerfile LABEL.
# Test command inside the image, from the repository root: PYTHONPATH=src python -m pytest -q -p no:cacheprovider
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${OCE_MATH_REPO:-$(cd "$HERE/../.." && pwd)}
REV=${1:-main}
G="git -c safe.directory=* -C $REPO"
DIR=tools/test-image

VERSION=$($G show "$REV:$DIR/Dockerfile" | sed -n 's/^LABEL oce.math.test-image.version="\(.*\)"$/\1/p')
[ -n "$VERSION" ] || { echo "version not found in $REV:$DIR/Dockerfile" >&2; exit 1; }
IMAGE=oce-math-test:$VERSION

TMP=$(mktemp -d /tmp/oce-math-test-image.XXXXXX)
trap 'rm -rf "$TMP"' EXIT
$G archive "$REV" "$DIR" | tar -x -C "$TMP"

echo "building $IMAGE from $REV ($($G rev-parse --short "$REV"))"
nice -n 10 docker build --pull -t "$IMAGE" "$TMP/$DIR"

# Check without network, as the tests run.
docker run --rm --network none "$IMAGE" python -c "
import sys
import mcp, sympy, numpy, scipy, mpmath, pydantic, pytest, hypothesis
assert sys.version_info >= (3, 12), sys.version
print('python', sys.version.split()[0], '| imports OK')
"
docker image inspect "$IMAGE" --format 'image {{.Id}}'
echo "ready: $IMAGE"

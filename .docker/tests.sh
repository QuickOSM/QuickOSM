#!/usr/bin/env bash
# Run the tests in a qgis/qgis Docker image, pytest arguments can be given.
# e.g. .docker/tests.sh or QGIS_VERSION=4.4 .docker/tests.sh -k processing
set -e
cd "$(dirname "$0")"

export QGIS_VERSION=${QGIS_VERSION:-3.44}
export USER_ID GROUP_ID
USER_ID=$(id -u)
GROUP_ID=$(id -g)
echo "Running the tests with QGIS ${QGIS_VERSION}"

docker compose -f docker-compose-qgis.yml run --rm qgis \
  sh -c 'pip3 install -q --user --break-system-packages -r requirements/test.txt && python3 -m pytest -v "$@"' \
  sh "$@"

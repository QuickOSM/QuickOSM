#!/usr/bin/env bash
# Generate the Processing documentation in docs/processing, used by the mkdocs website.
# QGIS 4.4 by default, e.g. .docker/processing_doc.sh or QGIS_VERSION=4.6 .docker/processing_doc.sh
set -e
cd "$(dirname "$0")"

export QGIS_VERSION=${QGIS_VERSION:-4.4}
export USER_ID GROUP_ID
USER_ID=$(id -u)
GROUP_ID=$(id -g)
OUTPUT=${OUTPUT:-docs/processing}
echo "Generating the Processing documentation with QGIS ${QGIS_VERSION}"

docker compose -f docker-compose-qgis.yml run --rm qgis \
  sh -c 'PYTHONPATH="/plugin:${PYTHONPATH}" python3 .docker/processing_doc.py "$1"' \
  sh "${OUTPUT}"

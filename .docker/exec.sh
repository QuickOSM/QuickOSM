#!/usr/bin/env bash
export $(grep -v '^#' .env | xargs)

PACKAGES="pytest pytest-qgis pytest-qt"
docker exec -t qgis sh -c "pip3 install --break-system-packages ${PACKAGES} || pip3 install ${PACKAGES}"

docker exec -t -e QT_QPA_PLATFORM=offscreen qgis sh \
  -c "cd /tests_directory && python3 -m pytest ${PLUGIN_NAME}/test -v $*"

#!/usr/bin/env bash
export $(grep -v '^#' .env | xargs)

REQUIREMENTS="/tests_directory/requirements/test.txt"
docker exec -t qgis sh -c "pip3 install --break-system-packages -r ${REQUIREMENTS} || pip3 install -r ${REQUIREMENTS}"

docker exec -t -e QT_QPA_PLATFORM=offscreen qgis sh \
  -c "cd /tests_directory && python3 -m pytest tests -v $*"

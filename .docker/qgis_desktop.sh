#!/usr/bin/env bash
# QGIS Desktop from a qgis/qgis Docker image, with the plugin of this repository enabled.
# The QGIS profile is stored in .qgis-profiles, created by `make qgis-desktop-docker`.
# QGIS 4.4 by default, e.g. QGIS_VERSION=3.44 .docker/qgis_desktop.sh
set -e
cd "$(dirname "$0")"

export QGIS_VERSION=${QGIS_VERSION:-4.4}
export USER_ID GROUP_ID
USER_ID=$(id -u)
GROUP_ID=$(id -g)
echo "QGIS Desktop ${QGIS_VERSION}"

# The X11 display of the host, also working with XWayland.
docker compose -f docker-compose-qgis.yml run --rm \
  -e DISPLAY \
  -e QT_QPA_PLATFORM=xcb \
  -e XAUTHORITY=/tmp/.Xauthority \
  -e QGIS_PLUGINPATH=/plugin \
  -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
  -v "${XAUTHORITY:-${HOME}/.Xauthority}:/tmp/.Xauthority:ro" \
  qgis qgis --profiles-path /plugin/.qgis-profiles --profile dev "$@"

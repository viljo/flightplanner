#!/bin/bash

set -e
if [ $(pwd | awk -F'/' '{print $NF}') == "ci" ];then
    cd ..
fi
export CI_REGISTRY_IMAGE=${CI_REGISTRY_IMAGE:-"qgis_openinventor_impex"}
export IMAGE_TAG=${IMAGE_TAG:-"latest"}
./scripts/docker_build.sh
docker run -v $(pwd):/app  -e QTWEBENGINE_DISABLE_SANDBOX=1 -e QT_QPA_PLATFORM=offscreen -e QT_DEBUG_PLUGINS=1  -it $CI_REGISTRY_IMAGE pytest FlightPath OpenInventor Units --cov --cov-report=term --cov-report=xml:cov.xml --cov-config=.coveragerc
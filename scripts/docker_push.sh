
#/bin/bash
export CI_REGISTRY_IMAGE=${CI_REGISTRY_IMAGE:-"qgis_openinventor_impex"}
export IMAGE_TAG=${IMAGE_TAG:-"latest"}
scripts/docker_login.sh
scripts/docker_build.sh
docker image push registry.gitlab.com/viljosson/$CI_REGISTRY_IMAGE/$CI_REGISTRY_IMAGE:$IMAGE_TAG
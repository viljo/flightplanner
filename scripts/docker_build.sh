
#/bin/bash
if [ $(pwd | awk -F'/' '{print $NF}') == "ci" ];then
    cd ..
fi
export CI_REGISTRY_IMAGE=${CI_REGISTRY_IMAGE:-"qgis_openinventor_impex"}
export IMAGE_TAG=${IMAGE_TAG:-"latest"}

if [ -z "$(docker images -q $CI_REGISTRY_IMAGE:$IMAGE_TAG 2> /dev/null)" ]; then
    docker build -t $CI_REGISTRY_IMAGE:$IMAGE_TAG ci
    docker image tag $CI_REGISTRY_IMAGE:$IMAGE_TAG registry.gitlab.com/viljosson/$CI_REGISTRY_IMAGE/$CI_REGISTRY_IMAGE:$IMAGE_TAG
fi


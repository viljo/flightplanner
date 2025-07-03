# Docker
* Docker may be used to build and test the code in the same way as CI.
* The docker image is built using the Dockerfile in the ci directory of the repo.
* The docker image is pushed to the gitlab docker registry.
## Installation
* Install docker via https://docs.docker.com/engine/install/ubuntu/
* After installation, run `scripts/docker_setup.sh` to setup docker
## Login
* Run `scripts/login.sh` to login to the gitlab docker registry. The user and password should be svaed in ~./ci-user and ~./ci-pat respectively. These are generated using https://docs.gitlab.com/user/project/deploy_tokens/#create-a-deploy-token
## Building
* Run `scripts/build.sh` to build the image.
## Testing
* Run `scripts/run_tests.sh` to run tests. This will build the image if it does not exist.
## Pushing
* Run `scripts/docker_push.sh` to push the image to the gitlab docker registry.

# Pipline
* There are two parts of the pipeline: a builder and a tester
## Builder
* The builder is responsible for building the image and pushing it to the gitlab docker registry.
* The builder should be triggered by a push to the main branch, but can be triggered manually.
## Tester
* The tester is responsible for running the tests and reporting the results.
* The tester should be triggered by a push to the dev branch, or any MR to the dev branch.

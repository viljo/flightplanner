#!/bin/bash
set -e  # Exit on errors

GITLAB_PROJECT_ID="${CI_PROJECT_ID:-60958505}"
CI_API_URL="${CI_API_V4_URL:-https://gitlab.com/api/v4}"
GITLAB_BRANCH="${GITLAB_BRANCH:-$CI_MERGE_REQUEST_TARGET_BRANCH_NAME}"
COVERAGE_FILE="${COVERAGE_FILE:-"cov.xml"}"

# Use CI_JOB_TOKEN in GitLab CI/CD, otherwise fallback to Personal Access Token (PAT)
if [ -n "$CI_JOB_TOKEN" ]; then
    AUTH_HEADER="JOB-TOKEN: $CI_JOB_TOKEN"
elif [ -n "$GITLAB_PAT" ]; then
    AUTH_HEADER="PRIVATE-TOKEN: $GITLAB_PAT"
else
    echo "❌ No authentication token found. Set GITLAB_PAT for local use."
    exit 1
fi

# Get current coverage from XML file
if [ ! -f ${COVERAGE_FILE} ]; then
    echo "⚠️ Could not find $COVERAGE_FILE. Running tests again with coverage"
    pytest FlightPath OpenInventor Units --cov --cov-config=.coveragerc --cov-report=xml:${COVERAGE_FILE}
fi
COVERAGE_NEW=$(xmllint --xpath "string(//coverage/@line-rate)" ${COVERAGE_FILE})
COVERAGE_NEW_PERCENT=$(echo "$COVERAGE_NEW * 100" | bc -l | xargs printf "%.0f")
echo "New Coverage: $COVERAGE_NEW_PERCENT%"

# Get previous pipeline ID
PIPELINE_ID=$(curl -s --header "$AUTH_HEADER" \
  "$CI_API_URL/projects/$GITLAB_PROJECT_ID/pipelines?ref=$GITLAB_BRANCH&status=success&order_by=updated_at&sort=desc&per_page=1" | jq -r '.[0].id')

if [ -z "$PIPELINE_ID" ] || [ "$PIPELINE_ID" = "null" ]; then
    echo "⚠️ No previous successful pipeline found. Assuming first run."
    COVERAGE_OLD=$COVERAGE_NEW
else
    # Get job ID for the test job in the previous pipeline
    TRIGGERED_ID=$(curl -s --header "$AUTH_HEADER" \
      "$CI_API_URL/projects/$GITLAB_PROJECT_ID/pipelines/$PIPELINE_ID/bridges" | jq -r '.[].downstream_pipeline.id')

    if [ -z "$TRIGGERED_ID" ] || [ "$TRIGGERED_ID" = "null" ]; then
        echo "⚠️ No triggered job found in previous pipeline. Assuming first run."
        COVERAGE_OLD=$COVERAGE_NEW_PERCENT
    else
        # Download the coverage artifact
        COVERAGE_OLD=$(curl -s --header "$AUTH_HEADER" \
            "$CI_API_URL/projects/$GITLAB_PROJECT_ID/pipelines/$TRIGGERED_ID/jobs" | jq -r '.[1].coverage')
    fi
fi

# Compare coverage
if (( $(echo "$COVERAGE_NEW_PERCENT < $COVERAGE_OLD" | bc -l) )); then
    echo "❌ Coverage decreased from $COVERAGE_OLD% to $COVERAGE_NEW_PERCENT%! Please improve test coverage before merging."
    exit 1
fi

echo "✅ Coverage maintained or improved: $COVERAGE_NEW_PERCENT%"
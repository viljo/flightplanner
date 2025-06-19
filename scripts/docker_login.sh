#!/bin/bash

# Default values from environment variables or files
DEFAULT_USER=${CI_USER:-$(cat ~/.ci-user 2>/dev/null || echo "")}
DEFAULT_PAT=${CI_PAT:-$(cat ~/.ci-pat 2>/dev/null || echo "")}

# Initialize variables
USER=""
PASSWORD=""

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -u|--user)
            USER="$2"
            shift 2
            ;;
        -p|--password)
            PASSWORD="$2"
            shift 2
            ;;
        -h|--help)
            echo "Usage: $0 [OPTIONS]"
            echo "Options:"
            echo "  -u, --user USER        Docker registry username"
            echo "  -p, --password PASS    Docker registry password"
            echo "  -h, --help             Show this help message"
            echo ""
            echo "If user is not set, uses CI_USER environment variable or ~/.ci-user file"
            echo "If password is not set, uses CI_PAT environment variable or ~/.ci-pat file"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use -h or --help for usage information"
            exit 1
            ;;
    esac
done

# Use provided flags or fall back to defaults
FINAL_USER=${USER:-$DEFAULT_USER}
FINAL_PAT=${PASSWORD:-$DEFAULT_PAT}

# Check if we have both user and password
if [[ -z "$FINAL_USER" ]]; then
    echo "Error: No user specified. Use -u flag or set CI_USER environment variable"
    exit 1
fi

if [[ -z "$FINAL_PAT" ]]; then
    echo "Error: No password specified. Use -p flag or set CI_PAT environment variable"
    exit 1
fi

# Perform docker login
cat "$FINAL_PAT" | docker login registry.gitlab.com -u "$FINAL_USER" --password-stdin 
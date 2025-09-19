#/bin/bash
#
# Builds the directory using the pb_tool.
# Requires pb_tool and zip to be installed.
#
# --version: Specifies the version set in metadata.txt. If not provided, defaults to 'localbuild'.
#            Example: --version 1.2.3
#
# --add_timestamp: If present, adds a timestamp to the end of the version.

DEAFULT_VERSION=localbuild

while [[ $# -gt 0 ]]; do
    case "$1" in
        --version)
        echo set version to $2
            VERSION="$2"
            shift
            shift
            ;;
        --add_timestamp)
            ADD_TIMESTAMP=1
            shift
            ;;
        *)
            echo "Unknown parameter passed: $1"
            exit 1
            ;;
    esac
done

if [ -z "$VERSION" ]; then
        VERSION=$DEAFULT_VERSION
fi

if [ ! -z "$ADD_TIMESTAMP" ]; then
    TIME=`date +%FT%R`
    VERSION="${VERSION}-${TIME}"
fi

sed -i -E "s/(^version=).*$/\1$VERSION/" metadata.txt
pb_tool version
echo "Note! About to run pb_tool validate. Reported issue 'Unable to determine location of your QGIS Plugin directory.' can be ignored
pb_tool validate
pb_tool compile
pb_tool translate
pb_tool zip
#!/bin/sh
# Fail unless an image's version labels equal the expected release version.
# usage: tools/check_version_labels.sh <image> <version>
set -eu

image="$1"
expected="$2"
status=0
for label in version org.opencontainers.image.version; do
  actual=$(docker inspect -f "{{ index .Config.Labels \"$label\" }}" "$image")
  if [ "$actual" = "$expected" ]; then
    echo "$label: $actual"
  else
    echo "::error::Image label $label is '$actual' but the release tag is '$expected'; update the Dockerfile labels before tagging."
    status=1
  fi
done
exit "$status"

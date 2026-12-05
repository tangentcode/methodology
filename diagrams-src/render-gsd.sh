#!/bin/sh
# Render a .gsd diagram to SVG with the platform's gs-sketch element.
#   PLATFORM_DIR=/path/to/platform ./render-gsd.sh petri.gsd out.svg
# PLATFORM_DIR is a checkout of tangentcode/platform where `npm ci` has run.
set -e
: "${PLATFORM_DIR:?set PLATFORM_DIR to a platform checkout}"
here=$(cd "$(dirname "$0")" && pwd)
in=$(realpath "$1"); out=$(realpath -m "$2")
cd "$PLATFORM_DIR"
PLATFORM_DIR=$(pwd) GSD_IN="$in" SVG_OUT="$out" npx vitest run --config "$here/render-gsd.config.mts"

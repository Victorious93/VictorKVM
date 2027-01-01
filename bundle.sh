#!/bin/bash
# Stage only public project files. Do not package a working directory or identity.
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d ./build.XXXXXXXX)
trap 'rm -rf "$work"' EXIT
kit=$work/victorkvm-arm64
mkdir "$kit"
cp README.md ROADMAP.md install.sh server_asset.py portable.py victorkvm.py health.py "$kit/"
python3 server_asset.py "$kit/server.zip"
unzip -tq "$kit/server.zip"
(cd "$kit" && sha256sum ./* > SHA256SUMS)
tar -C "$work" -czf "$work/victorkvm-arm64.tar.gz" victorkvm-arm64
ln "$work/victorkvm-arm64.tar.gz" .

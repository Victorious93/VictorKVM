#!/bin/bash
# Run as a regular user from a trusted checkout on a dedicated Pi.
set -euo pipefail
[[ ( $# == 2 || ( $# == 3 && ${3:-} == --offline ) ) && $EUID != 0 && $(dpkg --print-architecture) == arm64 ]] || {
    echo "Run as a regular user on arm64: bash install.sh PI_IP CLIENT_CIDR [--offline]" >&2
    exit 1
}
cd "$(dirname "$0")"
for file in /usr/local/bin/{hbbs,hbbr} /etc/victorkvm.nft /etc/systemd/system/victorkvm-{filter,id,relay}.service /var/lib/victorkvm; do
    if sudo test -e "$file"; then
        echo "Existing installation or conflict at $file. Stopping." >&2
        exit 1
    fi
done
if getent passwd victorkvm >/dev/null || getent group victorkvm >/dev/null; then
    echo "Existing victorkvm account or group. Stopping." >&2
    exit 1
fi
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
source_dir=$PWD
cp victorkvm.py server_asset.py "$work/"
cd "$work"
python3 victorkvm.py "$1" "$2"
ip -4 -o addr show | awk '{split($4,a,"/"); print a[1]}' | grep -Fxq "$1" || {
    echo "Pi does not own $1" >&2; exit 1
}
sudo /usr/sbin/nft -c -f generated/victorkvm.nft
if [[ ${3:-} == --offline ]]; then
    python3 server_asset.py server.zip --offline "$source_dir/server.zip"
else
    python3 server_asset.py server.zip
fi
unzip -jq server.zip '*/hbbs' '*/hbbr' || {
    # Some releases place the executables at archive root.
    unzip -jqo server.zip hbbs hbbr
}
sudo install -m 0755 hbbs hbbr /usr/local/bin/
sudo systemd-analyze verify generated/*.service
sudo useradd --system --user-group --home-dir /var/lib/victorkvm --no-create-home --shell /usr/sbin/nologin victorkvm
sudo install -m 0644 generated/victorkvm.nft /etc/
sudo install -m 0644 generated/*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now victorkvm-id.service victorkvm-relay.service
for attempt in {1..30}; do
    if sudo systemctl is-active --quiet victorkvm-id && sudo systemctl is-active --quiet victorkvm-relay && sudo test -s /var/lib/victorkvm/id_ed25519.pub; then
        sudo cat /var/lib/victorkvm/id_ed25519.pub | python3 -c 'import sys, victorkvm; print(victorkvm.profile(sys.argv[1], sys.stdin.read()))' "$1"
        exit 0
    fi
    sleep 1
done
echo "Startup incomplete. Check sudo journalctl -u victorkvm-id -u victorkvm-relay -u victorkvm-filter" >&2
exit 1

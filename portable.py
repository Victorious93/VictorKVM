"""Write one private NetworkManager profile. No live network changes."""
import argparse
import os
from pathlib import Path
import secrets
import uuid

from victorkvm import render


def generate(mode, directory):
    kind, interface, subnet = {
        "hotspot": ("wifi", "wlan0", "192.168.76"),
        "usb": ("ethernet", "usb0", "192.168.77"),
    }[mode]
    host, clients = subnet + ".1", subnet + ".0/24"
    render(host, clients)
    name = "victorkvm-" + mode
    body = f"""[connection]
id={name}
uuid={uuid.uuid4()}
type={kind}
interface-name={interface}
autoconnect=false

[ipv4]
method=manual
address1={host}/24
never-default=true

[ipv6]
method=disabled
"""
    if mode == "hotspot":
        body += f"""
[wifi]
mode=ap
band=bg
ssid=VictorKVM-{secrets.token_hex(3)}

[wifi-security]
key-mgmt=wpa-psk
proto=rsn;
psk={secrets.token_hex(16)}
"""
    path = directory / (name + ".nmconnection")
    fd = os.open(path, os.O_WRONLY | os.O_EXCL | os.O_CREAT, 0o600)
    with os.fdopen(fd, "w") as output:
        output.write(body)
    return path, host, clients


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["usb", "hotspot"])
    args = parser.parse_args()
    try:
        path, host, clients = generate(args.mode, Path.cwd())
    except OSError as error:
        parser.error(str(error))
    print(f"Created {path}. No network changes. Server arguments: {host} {clients}")

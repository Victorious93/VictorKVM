"""Generate a private RustDesk server configuration for a dedicated Linux Pi."""
import argparse
import ipaddress
from pathlib import Path

PRIVATE = tuple(map(ipaddress.ip_network, (
    "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10"
)))


def render(address, clients):
    host = ipaddress.IPv4Address(address)
    network = ipaddress.IPv4Network(clients)
    if not any(host in block for block in PRIVATE):
        raise ValueError("Use a private LAN or overlay IPv4 address")
    if not any(network.subnet_of(block) for block in PRIVATE):
        raise ValueError("Clients must be a private or overlay IPv4 subnet")
    if network.prefixlen < 24:
        raise ValueError("Choose a small client subnet (/24 through /32)")
    if network.prefixlen <= 30 and host in (network.network_address, network.broadcast_address):
        raise ValueError("Choose a usable host address")
    files = {"victorkvm.nft": f"""# Only this table is replaced. Reserve the standard RustDesk ports.
table inet victorkvm
flush table inet victorkvm
table inet victorkvm {{
    chain input {{
        type filter hook input priority -10; policy accept;
        iifname "lo" accept
        ip daddr {host} ip saddr {network} tcp dport 21115-21117 accept
        ip daddr {host} ip saddr {network} udp dport 21116 accept
        tcp dport 21115-21119 drop
        udp dport 21116 drop
    }}
}}
""", "victorkvm-filter.service": """[Unit]
Description=VictorKVM private network filter
After=nftables.service
Before=victorkvm-id.service victorkvm-relay.service

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/sbin/nft -f /etc/victorkvm.nft
"""}
    for role, command in (("id", f"hbbs -k _ -r {host}:21117"), ("relay", "hbbr -k _")):
        dependency = "victorkvm-filter.service"
        check = ""
        if role == "relay":
            dependency += " victorkvm-id.service"
            check = "ExecStartPre=/usr/bin/test -s /var/lib/victorkvm/id_ed25519\n"
        files[f"victorkvm-{role}.service"] = f"""[Unit]
Description=VictorKVM {role} server
Requires={dependency}
After=network-online.target {dependency}
Wants=network-online.target

[Service]
User=victorkvm
Group=victorkvm
StateDirectory=victorkvm
StateDirectoryMode=0700
WorkingDirectory=/var/lib/victorkvm
UMask=0077
{check}ExecStart=/usr/local/bin/{command}
Restart=on-failure
RestartSec=5
NoNewPrivileges=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectSystem=strict
ProtectHome=yes
ProtectKernelModules=yes
ProtectKernelTunables=yes
ProtectControlGroups=yes
CapabilityBoundingSet=
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX

[Install]
WantedBy=multi-user.target
"""
    return files


def profile(address, public_key):
    import base64
    host = ipaddress.IPv4Address(address)
    key = public_key.strip()
    if len(base64.b64decode(key, validate=True)) != 32:
        raise ValueError("Expected a 32-byte public key from id_ed25519.pub")
    return f"ID server: {host}:21116\nRelay server: {host}:21117\nKey: {key}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("address", help="Stable private IPv4 address of the Pi")
    parser.add_argument("clients", help="Trusted client CIDR, e.g. 192.168.50.0/24")
    parser.add_argument("--profile", action="store_true", help="Read only the installed public key")
    args = parser.parse_args()
    try:
        files = render(args.address, args.clients)
        if args.profile:
            print(profile(args.address, Path("/var/lib/victorkvm/id_ed25519.pub").read_text()))
        else:
            out = Path("generated")
            out.mkdir(mode=0o700)
            for name, body in files.items():
                (out / name).write_text(body)
            print("Review generated/ before installing. No services were changed.")
    except (ValueError, OSError) as error:
        parser.error(str(error))

"""Read-only VictorKVM server diagnostics for a trusted checkout on Linux."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys

from victorkvm import profile, render


def run(*args, data=None):
    return subprocess.run(args, input=data, text=True, capture_output=True,
                          check=True, timeout=10, env={"PATH": "/usr/sbin:/usr/bin",
                                                      "LC_ALL": "C"}).stdout


def firewall(expected, execute=run):
    # Render the expected table with the host's nft version in a disposable
    # namespace. The only nft operation on the host network is "list".
    commands = ("nft", "-n", "list", "table", "inet", "victorkvm")
    actual = execute(*commands)
    reference = execute("unshare", "--net", "--", "sh", "-ec",
                        "nft -f - && nft -n list table inet victorkvm", data=expected)
    return bool(reference.strip()) and actual == reference


def listeners(output, name, ports, address):
    found = set()
    for line in output.splitlines():
        fields = line.split()
        if len(fields) < 6 or f'("{name}",' not in line:
            continue
        host, _, port = fields[3].rpartition(":")
        if host in ("*", "0.0.0.0", "[::]", address):
            found.add(port)
    return set(map(str, ports)) <= found


def identity(directory, address):
    private = directory / "id_ed25519"
    public = directory / "id_ed25519.pub"
    folder = directory.lstat()
    if not stat.S_ISDIR(folder.st_mode) or folder.st_mode & 0o077:
        return False
    for path in (private, public):
        info = path.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != folder.st_uid
                or info.st_size == 0 or info.st_size > 256):
            return False
    if private.stat().st_mode & 0o077:
        return False
    profile(address, public.read_text("ascii"))
    return True


def inspect(address, clients, execute=run, root=Path("/")):
    files = render(address, clients)
    checks = {}

    def check(label, probe):
        try:
            checks[label] = "pass" if probe() else "fail"
        except (OSError, ValueError, subprocess.SubprocessError):
            checks[label] = "unavailable"

    def address_present():
        return any(row.split()[3].split("/")[0] == address
                   for row in execute("ip", "-o", "-4", "addr", "show", "up").splitlines()
                   if len(row.split()) >= 4)

    check("address", address_present)
    check("live_filter", lambda: firewall(files["victorkvm.nft"], execute))
    for filename, body in files.items():
        base = "etc/systemd/system" if filename.endswith(".service") else "etc"
        path = root / base / filename
        check(filename, lambda: path.read_bytes() == body.encode())
        if filename.endswith(".service"):
            check(filename + ".active", lambda: execute(
                "systemctl", "is-active", filename).strip() == "active")
    for proto, process, ports in (("t", "hbbs", [21115, 21116]),
                                  ("u", "hbbs", [21116]), ("t", "hbbr", [21117])):
        check(process + ("_tcp" if proto == "t" else "_udp"),
              lambda: listeners(execute("ss", "-Hlnp" + proto), process, ports, address))
    state = root / "var/lib/victorkvm"
    check("identity", lambda: identity(state, address))
    record = {"version": 1, "checks": checks, "ok": all(v == "pass" for v in checks.values())}
    if checks["identity"] == "pass":
        record["public_key_sha256"] = hashlib.sha256(
            (state / "id_ed25519.pub").read_bytes().strip()).hexdigest()
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("address")
    parser.add_argument("clients")
    args = parser.parse_args()
    try:
        result = inspect(args.address, args.clients)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

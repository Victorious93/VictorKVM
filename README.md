# VictorKVM

Portable remote support for the Victorious Framework, by Victorious.

**Developer preview • private server only.** Run RustDesk OSS ID and relay services on a dedicated Pi Zero 2 W or Pi 5 with 64-bit Raspberry Pi OS Lite. The Pi boots its own microSD card. This version needs a configured private network and a RustDeskV host on the computer. USB networking requires gadget setup. It grants no desktop access.

## First run

Use a trusted private LAN with a DHCP reservation for the Pi. Both phone and PC must reach the Pi. Use reliable power independent of the PC if you need service during reboots. The default installer downloads the server. See [offline setup](#offline-setup) for a staged installation. Subsequent LAN sessions can operate offline.

For a fresh Pi with systemd and nftables, reserve TCP 21115–21119 and UDP 21116 for this project. Avoid other firewall managers or an existing RustDesk installation. Replace the example IP and client network below. The installer uses sudo to add a system account, binaries, firewall table and boot services. Review the generated files first.

```bash
sudo apt update
sudo apt install -y git python3 curl ca-certificates unzip nftables iproute2
git clone https://github.com/Victorious93/VictorKVM.git
cd VictorKVM
python3 -m unittest -v
python3 victorkvm.py 192.168.50.2 192.168.50.0/24
cat generated/*
bash install.sh 192.168.50.2 192.168.50.0/24
```

The installer checks the [ARM64 release digest](https://github.com/rustdesk/rustdesk-server/releases/tag/1.1.16), local address, firewall syntax and service files. It refuses to overwrite an existing deployment. A partial failure can leave files installed. Inspect errors before retrying.

Enter the printed **ID server**, **Relay server** and **Key** under Settings → Network on both [RustDeskV clients](https://github.com/Victorious93/rustdeskV/blob/main/docs/MANUAL.md). Leave API blank for OSS. Use trusted signed builds and approve the first session on the PC. Keep the private key and database in /var/lib/victorkvm on the Pi. Never export them as USB storage. Give each Pi its own identity.

## Offline setup

Use a trusted Linux checkout with Python 3, curl, CA certificates, tar, gzip and unzip. Run `bash bundle.sh` while online, or extract the victorkvm-arm64 Actions artifact from a trusted main build. The kit contains the pinned upstream server archive and project scripts. It excludes generated network profiles and identity files. Keep the upstream [RustDesk server license and source](https://github.com/rustdesk/rustdesk-server/tree/1.1.16) with any redistribution.

Prepare 64-bit Raspberry Pi OS with systemd, sudo, Python 3, unzip, nftables, iproute2, coreutils and util-linux beforehand. The kit does not contain OS packages. Copy the tarball to the Pi. Extract in an empty directory, then use your actual Pi IP and allowed subnet.

```bash
tar -xzf victorkvm-arm64.tar.gz
cd victorkvm-arm64
sha256sum -c SHA256SUMS
bash install.sh 192.168.50.2 192.168.50.0/24 --offline
```

The manifest detects transfer errors. Verify the origin separately. Offline mode stops on a missing or altered server.zip and never falls back to a download. The fresh-install restrictions above still apply.

## Portable network preview

Choose **one** network before server installation. These profiles require NetworkManager. Use the Pi console, since switching Wi-Fi can disconnect SSH. Avoid overlapping subnets. Use a dedicated Pi with forwarding disabled. These profiles do not set up internet sharing or DHCP.

| Mode | Pi interface | Pi address | Client settings |
| --- | --- | --- | --- |
| hotspot | wlan0 with AP support | 192.168.76.1/24 | PC .2 and phone .3 on 192.168.76.0/24 |
| usb | existing usb0 Ethernet gadget | 192.168.77.1/24 | PC 192.168.77.2/24 |

Use a trusted private folder. The script refuses to overwrite an existing file. The hotspot file contains a random SSID and WPA2 password. Read them privately on the Pi. Keep the file out of backups shared with others.

```bash
mode=hotspot  # or usb
python3 portable.py "$mode"
sudo install -m 600 -o root -g root "victorkvm-$mode.nmconnection" /etc/NetworkManager/system-connections/
sudo nmcli connection load "/etc/NetworkManager/system-connections/victorkvm-$mode.nmconnection"
```

Activate the profile only after reviewing it. Use the server arguments printed by the generator with install.sh and health.py.

```bash
sudo nmcli connection up "victorkvm-$mode"
```

Leave gateway and DNS empty on clients where supported. USB requires prior gadget configuration and any required PC driver. A phone needs a separate route to reach a USB-only server. See [Raspberry Pi USB gadget mode](https://www.raspberrypi.com/news/usb-gadget-mode-in-raspberry-pi-os-ssh-over-usb/). A different network requires matching firewall and relay settings. Automatic switching is pending. To disconnect, run `sudo nmcli connection down "victorkvm-$mode"`. Autoconnect is off, so reactivate after reboot.

## Verify on hardware

From a trusted checkout on the Pi, substitute your original address and allowed network. Run before and after a reboot.

```bash
sudo python3 health.py 192.168.50.2 192.168.50.0/24
```

The JSON report checks the address, installed files, systemd status, live firewall, listener names and identity file permissions. Compare `public_key_sha256` across boots. This hashes the trimmed public key text. It is a comparison value, never a client key. Keep reports private because the fingerprint identifies your server.

Exit 0 means every local check passed. Exit 1 means a mismatch or an unavailable check. Exit 2 indicates invalid input or a fatal read error. The live comparison requires nft and util-linux unshare with network namespace support. Expected rules are loaded only in a temporary network namespace. The checker leaves host services and network rules unchanged. If the live filter fails, stop the servers until you verify the rules. A pass cannot establish client reachability, authentication, actual relay operation or protection by other firewall tables.

For individual checks, use the following commands.

```bash
sudo systemctl status victorkvm-{filter,id,relay} --no-pager
sudo nft list table inet victorkvm
sudo ss -lntup | grep -E '2111[5-9]'
sudo journalctl -u victorkvm-id -u victorkvm-relay -n 40 --no-pager
```

Check a session with WAN disconnected, repeat after reboot and confirm the public key stays unchanged. Verify that a device outside the permitted subnet cannot connect. Test relay separately with direct peer connections disabled. An active service alone does not prove session success.

The filter allows one private IPv4 client subnet (/24 through /32) to the chosen address. It drops other inbound traffic to the reserved ports including IPv6 and web clients, except loopback. Other firewall rules can still deny access. Never forward these ports publicly. Source IP filtering alone cannot authenticate users. Use an isolated LAN or authenticated VPN with access controls. A VPN still needs a reachable path. If another tool flushes nftables, protection can disappear. Stop the services before firewall changes.

To stop and disable both servers while preserving identity and leaving the filter in place, run

```bash
sudo systemctl disable --now victorkvm-relay.service victorkvm-id.service
```

See [the roadmap](ROADMAP.md) for hardware and integration milestones.

The [fleet integration plan](ROADMAP.md#5-fleet-integration-and-operating-modes) tracks portable hardware, private connectivity, power, phone control and recovery. Start with the private server checks above.

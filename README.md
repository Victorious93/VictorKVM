# VictorKVM

Portable remote support for the Victorious Framework, by Victorious.

**Developer preview • private server only.** Run RustDesk OSS ID and relay services on a dedicated Pi Zero 2 W or Pi 5 with 64-bit Raspberry Pi OS Lite. The Pi boots its own microSD card. This version needs an existing network and a RustDeskV host on the computer. Plugging in USB supplies power only. It grants no desktop access.

## First run

Use a trusted private LAN with a DHCP reservation for the Pi. Both phone and PC must reach the Pi. Use reliable power independent of the PC if you need service during reboots. The first installation needs internet access. Subsequent LAN sessions can operate offline.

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

## Verify on hardware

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

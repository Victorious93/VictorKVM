# VictorKVM roadmap

## 1. Private server preview

- [x] Generate systemd units, a scoped nftables table and RustDeskV profile text.
- [x] Add fresh ARM64 installation with pinned upstream archive digest.
- [x] Add read-only JSON diagnostics for local server state, live filter drift and identity comparisons.
- [ ] Verify on Zero 2 W and Pi 5. Record idle RAM, relay throughput, sustained temperature, power draw and reboot recovery. Test key mismatch, unauthorized network, filter failure and WAN loss.
- [x] Stage the server archive and scripts for offline installation on a prepared ARM64 OS.
- [ ] Bundle OS dependencies, add safe upgrades, rollback and encrypted identity backup.

## 2. Portable desktop support

- [x] Generate opt-in NetworkManager profiles for a static Wi-Fi hotspot or existing USB Ethernet gadget.
- [ ] Add DHCP, gadget initialization and safe switching using a data-capable OTG adapter. Check driver requirements on Windows and Linux. Test power loss and USB reconnect.
- [ ] Offer a read-only portable support volume with signed clients. Require explicit launch and approval on new PCs. Support reconnect only on enrolled machines with revocation and visible session status.
- [ ] Add separate Home and Portable profiles to RustDeskV with verified QR pairing. Keep the home Pi 5 available for PyraClaw, VictorLinux coordination and supported Wake-on-LAN targets. Use VictorMesh for private routing and VictorSuite for independently authorized terminal sessions.

## 3. Hardware console

- [ ] Prototype PiKVM separately on Zero 2 W with HDMI-to-CSI capture, USB HID and independent power. Test firmware display, keyboard, mouse and emergency disconnect. Check upstream licenses before distribution.
- [ ] Add authenticated console access in RustDeskV. Benchmark before co-hosting relay and video. Assign a single owner to the USB gadget controller and test mode transitions. A USB hub HAT may prevent device mode.

## 4. Boot and recovery

- [ ] Expose a verified PC-compatible VictorLinux image as read-only virtual media. Test UEFI boot selection, Secure Boot compatibility and Pi readiness before PC startup.
- [ ] Keep recovery separate from the installed desktop. Require confirmation for disk writes. Add encrypted transfer storage with exclusive ownership and safe eject. Never expose the Pi system volume.

## 5. Fleet integration and operating modes

**Handoff for Victorious.** The private server setup is a software preview. No combined appliance, physical validation or integrated controller is claimed. Start with [private server acceptance](README.md), then test each mode separately before combining them.

- [ ] **Portable hardware.** Target Zero 2 W, data-capable USB-A gadget adapter, 64–128 GB microSD as a starting option, reliable independent power and a compact ventilated enclosure. Add detachable HDMI-to-CSI capture for console use. Test weak host power, restart, safe disconnect and a physical mode selector. The original Zero v1.3 needs an external network path.
- [ ] **Network choices.** Offer isolated local hotspot with no WAN, existing LAN, private VictorMesh routing over WireGuard or Headscale, and opt-in cellular failover through a reachable private endpoint. Show route, cost warning and connection state. Test carrier NAT and WAN loss. Never switch to a public RustDesk server. Stop a session if the permitted route disappears.
- [ ] **Server and desktop.** Add paired-device discovery, verified QR or manual pairing, Home and Portable profiles, session status, encrypted settings backup and revocation in RustDeskV. Keep private keys device-local. A powered Pi can run the server without a PC. A flash drive alone cannot. Require a host client or hardware console to interact with a PC.
- [ ] **Console and recovery.** Support explicit choices for desktop, hardware KVM, boot media, recovery, encrypted storage and network bridge. Display required cables, host support and incompatible modes. Stop active sessions and safely eject media before reconfiguring USB. Provide physical disconnect. Test firmware screen, login, OS install on a spare drive, file recovery and rollback.
- [ ] **Control Center.** Track [VictorLinux](https://github.com/Victorious93/VictorLinux/blob/main/docs/raspberry-pi.md) device health, updates, boot image selection, recovery and the proposed minimal VictorLinux KVM profile. The ARM appliance and PC boot image are different builds.
- [ ] **Power and phones.** [Pyra Claw](https://github.com/Victorious93/pyra-claw) owns PC wake, ESP32 channels and the proposed powered USB Phone Rack. VictorLinux schedules jobs. Test a sleeping PC with the independent Pi 5 available. A wake acknowledgement does not prove OS readiness.

## 6. Permissions and release gates

- [ ] Default integrations off. Bind grants to paired identity, target, operation and expiry. Separate status, view, input, terminal, files, power, boot media and AI jobs. A paired network peer has no automatic desktop access. Revoke during an active session and confirm input stops, queued commands expire and reconnect requires fresh authorization.
- [ ] Droidcommand-AI requests supervised actions. VictorBots submits scoped work. VictorSuite owns terminal access. File-Manager limits transfers to selected folders. Victorious Flash validates boot images. VictorBridge catalogs verified artifacts after builds. Keep sensitive data out of activity logs.
- [ ] Publish measured results by board and release, including cold boot, RAM, temperatures, relay throughput, latency, power loss, bad key rejection, failover and restore. Record supported combinations and remaining failures in the fleet status board.

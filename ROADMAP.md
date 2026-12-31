# VictorKVM roadmap

## 1. Private server preview

- [x] Generate systemd units, a scoped nftables table and RustDeskV profile text.
- [x] Add fresh ARM64 installation with pinned upstream archive digest.
- [ ] Verify on Zero 2 W and Pi 5. Record idle RAM, relay throughput, sustained temperature, power draw and reboot recovery. Test key mismatch, unauthorized network, filter failure and WAN loss.
- [ ] Add offline package staging, safe upgrades, rollback and encrypted identity backup.

## 2. Portable desktop support

- [ ] Add offline Wi-Fi hotspot and optional USB Ethernet using a data-capable OTG adapter. Check driver requirements on Windows and Linux. Test power loss and USB reconnect.
- [ ] Offer a read-only portable support volume with signed clients. Require explicit launch and approval on new PCs. Support reconnect only on enrolled machines with revocation and visible session status.
- [ ] Add separate Home and Portable profiles to RustDeskV with verified QR pairing. Keep the home Pi 5 available for PyraClaw, VictorLinux coordination and supported Wake-on-LAN targets. Use VictorMesh for private routing and VictorSuite for independently authorized terminal sessions.

## 3. Hardware console

- [ ] Prototype PiKVM separately on Zero 2 W with HDMI-to-CSI capture, USB HID and independent power. Test firmware display, keyboard, mouse and emergency disconnect. Check upstream licenses before distribution.
- [ ] Add authenticated console access in RustDeskV. Benchmark before co-hosting relay and video. Assign a single owner to the USB gadget controller and test mode transitions. A USB hub HAT may prevent device mode.

## 4. Boot and recovery

- [ ] Expose a verified PC-compatible VictorLinux image as read-only virtual media. Test UEFI boot selection, Secure Boot compatibility and Pi readiness before PC startup.
- [ ] Keep recovery separate from the installed desktop. Require confirmation for disk writes. Add encrypted transfer storage with exclusive ownership and safe eject. Never expose the Pi system volume.

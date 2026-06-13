---
name: rtl-sdr-device-check
description: Verify RTL-SDR hardware detection and install drivers on remote server
source: auto-skill
extracted_at: '2026-06-13T04:19:43.461Z'
---

**Check RTL-SDR Device Detection**

1. **Check hardware presence**: Use `lsusb` to identify RTL-SDR devices connected to the system
2. **Install drivers**: Install `rtl-sdr` package via `apt-get install rtl-sdr`
3. **Test device functionality**: Run `rtl_test -t` to verify proper device operation
4. **Restart application**: Ensure the backend picks up the device by restarting PM2 process
5. **Verify in logs**: Look for '✅ Device:' confirmation in application logs

**Troubleshooting Steps**:
- If 'DEMO mode' appears in logs, check for driver installation issues
- If device not detected, verify udev rules are properly installed
- Check PM2 process status and restart if necessary
- Confirm application has permission to access the USB device

**Success Indicators**:
- ✅ 'Found X device(s)' message in logs
- ✅ 'Device:' confirmation with specific hardware details
- Normal operation of all RTL-SDR related features (ADS-B, NOAA, ISS)

**Relevance**: This skill addresses the core hardware validation step required before RTL-SDR applications can function properly, ensuring that both hardware detection and driver installation are working as expected.
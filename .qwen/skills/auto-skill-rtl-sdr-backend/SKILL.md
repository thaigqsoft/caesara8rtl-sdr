---
name: Start RTL-SDR Backend
description: Start the RTL-SDR Advanced backend server on port 8080 with proper process handling and status reporting.
source: auto-skill
extracted_at: '2026-06-13T07:30:00.000Z'
---

## Procedure
1. **Check for existing server**
   - Verify if port 8080 is in use (`lsof -i :8080`).
   - If occupied, terminate the process (`kill -9 <PID>`).

2. **Ensure virtual environment**
   - Create venv in `backend/venv` if missing.
   - Activate and install required packages (`flask`, `flask-cors`, `flask-socketio`).

3. **Start server**
   - Run `python3 app.py --port 8080` in background.
   - Save PID to `server.pid`.

4. **Verify startup**
   - Wait ~5 seconds.
   - Test endpoint with `curl -s -o /dev/null -w \"%{http_code}\" http://localhost:8080/`.
   - Expect `200` response.

5. **Ensure proper client connectivity**
   - Confirm that **all** frontend HTML files (e.g., `/frontend/index.html`, `/frontend/ads-b.html`, `/frontend/noaa.html`, `/frontend/iss.html`) have been updated to:
     1. Load `socket.io.min.js` from **local** path `/frontend/socket.io.min.js` (no CDN).
     2. Use `io(window.location.origin, { transports: ['polling'] })` to force HTTP long-polling, because the backend uses `async_mode='threading'` which does **not** support WebSocket.
   - Open the LAN URL (e.g., `http://192.168.76.166:8080/`) and **force a hard refresh** (Cmd+Shift+R on macOS / Ctrl+F5 on Windows) to bypass cached HTML.
   - If the fix is correct, the dashboard should change from "กำลังเชื่อมต่อ..." to "Connected" within a few seconds.

6. **Send status to ESP32 LCD**
   - Use `python3 /Volumes/DATA_SSD_1TB/lab/gitlab/ESP32-2432S028-LCD/udp_send_esp32.py` with:
     - `--color 00AAFF` (working)
     - `--project 'RTL-SDR' --text 'Starting server...' --level 50`
   - After success, send:
     - `--color 00FF88 --project 'RTL-SDR' --text '✅ Server running!' --level 100`

7. **Log and monitor**
   - View logs via `cat server.log`.
   - Use `ps -p <PID>` to confirm process.

This skill captures the full reproducible procedure for reliably starting the RTL-SDR backend.
---
name: RTL-SDR Frontend Connectivity Fix
description: Resolve LAN connectivity issues with RTL-SDR backend server by eliminating CDN dependencies and forcing polling transport for Socket.IO
type: reference
source: auto-skill
---

## Problem  
When accessing the RTL-SDR dashboard from LAN devices (e.g., `http://192.168.76.166:8080/`), the page would load indefinitely until ‘Connected’ never appeared. This occurred because:

1. **CDN Blocking**: The Tailwind CSS CDN (`https://cdn.tailwindcss.com`) and other external resources blocked the entire page load on some networks, preventing subsequent scripts (including `socket.io.min.js`) from loading.  
2. **WebSocket Transport Blocked**: The browser tried WebSocket first, causing long timeouts before falling back to HTTP long-polling.  
3. **No Cache Busting**: Browser cached the original HTML with broken script order.

## Solution  
1. **Eliminate CDN Dependencies**:  
   - Download critical libraries (Tailwind, socket.io) and host them locally in `/frontend/`.  
   - Update all HTML pages to reference local assets: `/frontend/tailwind.min.js` and `/frontend/socket.io.min.js`.  

2. **Force Immediate Socket.IO Export**:  
   - Move script initialization from `<body>` to `<head>` to ensure connection is attempted before any UI renders.  
   - Add `no-cache` meta tags to prevent browser caching of broken HTML.  

3. **Lock Transport to Polling**:  
   - Add `{ transports: ['polling'] }` to all `io()` calls to bypass WebSocket attempts entirely.  

## Step-by-Step Fix  
1. Download `https://cdn.tailwindcss.com` → save as `/frontend/tailwind.min.js`  
2. Run `python3 /Volumes/DATA_SSD_1TB/lab/gitlab/ESP32-2432S028-LCD/udp_send_esp32.py --color AA00FF --project 'RTL-SDR' --text '📡 Fixing...'` --level 50`  
3. Update HTML `<head>` order:  
   ```html
   <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
   <script src="/frontend/socket.io.min.js?v=3"></script>
   <script src="/frontend/tailwind.min.js?v=3"></script>
   ```  
4. Add no-cache meta tags and version query strings to all local scripts (`?v=3`).  
5. Test via `curl -I http://127.0.0.1:8080/frontend/socket.io.min.js` to confirm 200 OK.  

## Result  
After these changes:  
- LAN devices successfully connect to `http://192.168.76.166:8080/` and show “Connected”.  
- No more indefinite “กำลังเชื่อมต่อ...” hangs.  
- All dashboard features (ADS‑B, ISS, NOAA, Spectrum) now communicate with the Flask backend without falling back to error states.  

## References  
- [Socket.IO Transports Docs](https://socket.io/docs/v5/transport-parameters/)  
- [Flask Static Files Guide](https://flask.palletsprojects.com/en/latest/tutorial/static/)
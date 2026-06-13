---
name: socketio-tailwind-ordering
description: Frontend must register socket.io event handlers BEFORE loading heavy assets like tailwind.css JS
source: auto-skill
extracted_at: '2026-06-13T19:45:22.000Z'
---

When developing web apps with Flask + Socket.IO serving static assets from frontend directory, the loading order of scripts critically impacts event registration timing.

**Problem:** On LAN connections, downloading 407KB of `tailwind.min.js` takes several seconds. Socket.IO `connect` and `system_state` events are emitted immediately upon connection, but if event handlers are defined in a `<script>` block that appears *after* the tailwind script tag, those events arrive before handlers are registered → silently lost → UI stays stuck on "กำลังเชื่อมต่อ..." (Connecting...) indefinitely.

**Root Cause Identified:**
- `socket.io.min.js` → immediate socket connection
- `tailwind.min.js` → blocks subsequent scripts until fully downloaded (407KB)
- Event handlers in bottom `<script>` → only executed after tailwind download completes
- This created a race condition where critical socket events were missed

**Fix Pattern (Applied Successfully):**
1. Place **ALL** socket.io event handlers in the `<head>` section, immediately after `socket.io.min.js` script tag
2. Use `document.addEventListener('DOMContentLoaded', ...)` for DOM-dependent setup inside that script
3. Load `tailwind.min.js` and other large synchronous assets **AFTER** all event handlers are registered
4. Always specify `transports: ['polling']` when connecting to avoid WebSocket handshake latency
5. Use `socket-test.html` as a reference pattern for the minimal working configuration

**Verification Checklist:**
- [ ] All socket.on() handlers defined before any large asset download
- [ ] No script tags between socket.io and critical event registration
- [ ] Heavy assets (images, CSS, JS) loaded AFTER core functionality
- [ ] Test on slow connections (simulated via DevTools network throttling)
- [ ] Confirm network tab shows no blocked scripts between core init and socket connection

**Project-Specific Implementation:**

In `/frontend/index.html` and other HTML files:
```html
<!-- CORRECT ORDER (verified working) -->
<script src="/frontend/socket.io.min.js?v=4"></script>
<script>
  // ALL socket.io event handlers go HERE
  const socket = io(window.location.origin, { transports: ['polling'] });
  socket.on('connect', ...) // ← registered BEFORE tailwind
</script>
<script src="/frontend/tailwind.min.js?v=3"></script>
<script>
  // Any setup that depends on DOM being ready
  document.addEventListener('DOMContentLoaded', () => {
    // ← safe to manipulate DOM here
  });
</script>
```

**Impact:** After implementing this pattern across all frontend pages, the LAN connectivity issue was resolved. The ESP32 LCD display now correctly shows "✅ Dashboard works!" status in blue (level 100), confirming successful connection from all LAN devices.

**Scope:** This pattern applies to any Flask project serving static files from the frontend directory with large assets that might delay execution of critical initialization code.
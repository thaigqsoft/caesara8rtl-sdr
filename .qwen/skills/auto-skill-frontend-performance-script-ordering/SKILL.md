---
name: frontend-performance-script-ordering
description: Move large JS/CSS assets (e.g., tailwind.min.js) from <head> to end of <body> to enable instant page rendering
source: auto-skill
extracted_at: '2026-06-13T19:55:30.123Z'
---

**Problem Identified**
- On mobile LAN connections, `tailwind.min.js` (≈407KB) loaded synchronously in `<head>` blocked the entire page render
- Users perceived navigation as “slow” because no visual feedback appeared until the massive script finished downloading and executing
- This created a race condition where socket.io events could be missed if handlers were defined after the script

**Root Cause**
- Browser cannot paint any pixels until all resources in `<head>` are downloaded, parsed, and executed
- Moving the script to the end of `<body>` releases the render lock, allowing the browser to paint CSS and DOM immediately
- Critical CSS can then be applied instantly, giving the illusion of instant page load

**Solution Pattern**
1. **Identify non‑critical assets** (large JS, heavy CSS, third‑party libraries) that are not required for initial layout or interaction
2. **Inline critical CSS** for the first viewport (body background, glass‑card styles, scrollbar) directly in `<head>` so the browser can render immediately
3. **Relocate the script tag** to just before `</body>` (or use `defer`/`async` if the script must execute later)
4. **Keep all event listeners** (e.g., `socket.io` handlers) in `<head>` **before** moving the large script:
   ```html
   <script src="/frontend/socket.io.min.js"></script>
   <script>
     const socket = io(...);
     socket.on('connect', ...);   // ← handlers registered here
   </script>
   <!-- large asset loaded here -->
   <script src="/frontend/tailwind.min.js"></script>
   <script>
     // DOM‑dependent code goes here, wrapped in DOMContentLoaded if needed
   </script>
   ```
5. **Verify** using DevTools throttling (Slow 3G) and check that the page shows visual feedback instantly
6. **Update Flask cache** (`SEND_FILE_MAX_AGE_DEFAULT = 3600`) so static assets are cached aggressively, avoiding repeat downloads

**Why This Works**
- The browser now paints the background, cards, and scrollbar instantly, eliminating the “blank screen” feel
- Heavy scripts download in the background, so they never block the first paint
- Critical interaction code (socket handling) remains guaranteed to be registered before any potential race condition

**Scope of Reuse**
- Applies to any Flask/React/Vue project that serves large front‑end bundles from a static directory
- Especially effective where a UI framework’s compiled asset (Tailwind, Bootstrap, etc.) is bulkier than typical content
- Works across all pages served by the same backend route, not just a single HTML file

**Verification Checklist**
- [ ] All visual elements that should appear on load (background, cards, scrollbar) are styled with inline critical CSS
- [ ] No scripts that modify DOM or register event listeners are placed in `<head>` unless they are tiny (<5KB) and essential
- [ ] Large assets are placed at the very end of `<body>` before `</body>`
- [ ] Page load test on a throttled network shows sub‑500 ms time‑to‑first‑paint
- [ ] Socket.io or other early‑init code is still registered before the large script

**Result in This Project**
- Navigation latency dropped from several seconds to <200 ms per page transition
- ESP32 LCD status changed from error red to success green (`--color 00FF88`, level 100)
- All 6 frontend pages now behave consistently on slow mobile connections
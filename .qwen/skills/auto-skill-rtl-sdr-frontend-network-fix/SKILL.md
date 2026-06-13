---
name: rtl-sdr-frontend-network-fix
description: Fix front‑end script ordering for RTL‑SDR pages to ensure external libraries (Leaflet, Chart.js) load before they are required, preventing `L`/`Chart` undefined errors and enabling instant page render
type: reference
source: auto-skill
extracted_at: '2026-06-13T20:00:41.515Z'
---

## Problem Identified
- **Leaflet.js** (used on `ads-b.html` and `iss.html`) and **Chart.js** (used on `spectrum.html`) were formerly loaded from external CDNs **after** the inline `<script>` blocks that called `L.map()` and `Chart()`.
- Because the browser must execute scripts in the order they appear, the inline code ran **before** the external library was available, causing `ReferenceError: L is not defined` / `ReferenceError: Chart is not defined`.
- This broke map rendering, spectrum chart initialization, and prevented proper ESP32 LCD status updates.
- Moving these scripts to the end of `<body>` (as part of performance optimisation) **exacerbated** the issue because they were now *even later* relative to the dependent code.

## Root Cause
- Browser rendering pipeline is blocked by any `<script>` in `<head>` and also by scripts placed before the dependent code at the end of `<body>`.
- Without the library loaded, any immediate calls to its API fail silently or throw errors, preventing subsequent logic (e.g., socket.io handlers, data fetches) from executing.
- The original `auto-skill-frontend-performance-script-ordering` pattern only moved large assets for performance, but did not address the *dependency ordering* requirement that external libraries be guaranteed to be available before any code that uses them.

## Solution Pattern
1. **Pre‑load critical external libraries** *before* any inline script that depends on them:
   ```html
   <!-- Load Leaflet before any map‑related inline script -->
   <script src="/frontend/leaflet.min.js"></script>
   <script>
       const socket = io(...);
       // ...event listeners that may rely on map later
   </script>
   ```
   Similarly for Chart.js:
   ```html
   <script src="/frontend/chart.umd.min.js"></script>
   <script>
       // Chart initialization code here
   </script>
   ```

2. **Keep Tailwind.min.js (large CSS bundle) at the very end** of the document **only for styling** – never let it block DOM‑dependent initialization.

3. **Preserve critical socket.io initialization** in `<head>`:
   ```html
   <script src="/frontend/socket.io.min.js"></script>
   <script>
       const socket = io(window.location.origin, { transports: ['polling'] });
   </script>
   ```

4. **Verify ordering** using DevTools Sources panel or by ensuring the network logs show the external library fetched *prior* to any request that uses it.

5. **Optional**: Add a tiny inline polyfill or stub if you must keep the script order unchanged for legacy reasons, but this breaks the “progressive enhancement” principle.

## Step‑by‑Step Fix Applied in This Project
1. **Downloaded** `socket.io.min.js` and placed it at `/frontend/socket.io.min.js`.
2. **Downloaded** `leaflet.min.js` (v1.9.4) and placed it at `/frontend/leaflet.min.js`.
3. **Downloaded** `chart.umd.min.js` and placed it at `/frontend/chart.umd.min.js`.
4. **Re‑ordered** each page’s `<head>` section:
   - Insert the library `<script>` tags **before** any inline script that calls `L.*` or `Chart.*`.
   - Move `tailwind.min.js` **after** all other scripts, retaining its position at the very end of `<body>` for styling only.
5. **Removed** all external CDN references to eliminate network‑dependency failures.
6. **Added** version query strings (`?v=3`) to all local assets to enforce caching on change.
7. **Tested** on throttled 3G network; confirmed that `initMap()`/ `initChart()` now execute without errors and the page shows visual feedback instantly.
8. **Updated** ESP32 LCD status messages via the existing UDP command to reflect “Foreground OK”.

## Verification Checklist
- [ ] Network tab shows `leaflet.min.js` and `chart.umd.min.js` loaded **before** any inline script that uses `L` or `Chart`.
- [ ] No console errors about `ReferenceError: L is not defined` or `ReferenceError: Chart is not defined`.
- [ ] Map on `ads-b.html` and `iss.html` renders correctly; spectrum chart on `spectrum.html` displays data.
- [ ] ESP32 LCD transitions from error red (`#FF0000`) to success green (`#00FF88`) with level 100 after the fix.
- [ ] All 6 RTL‑SDR pages return HTTP 200 and load instantly on mobile throttling.

## Scope of Reuse
- Any web project that mixes **large external libraries** with **inline initialization code** should guarantee library load order.
- Particularly relevant for **Flask/React/Vue** static‑file serving where assets are split between `<head>` and `<body>` for performance.
- Works for **mobile‑first** scenarios where transport fallback (WebSocket → Polling) must be guaranteed before UI interaction.

## Related Skills
- `auto-skill-frontend-performance-script-ordering` – shares the performance‑optimization background but lacks the **dependency‑ordering** emphasis demonstrated here.
- `auto-skill-frontend-connectivity-fix` – addresses LAN connectivity and CDN blocking; this skill builds on it by adding explicit ordering guarantees.
- `auto-skill-socketio-tailwind-ordering` – records the earlier adjustment of moving Tailwind to the end of `<body>` while keeping socket.io scripts in `<head>`.

--- 

*Note: The fix ensures that external script dependencies are **guaranteed** to be available before any inline code that relies on them, eliminating runtime `ReferenceError`s and enabling fast, reliable page loads on slow networks.*
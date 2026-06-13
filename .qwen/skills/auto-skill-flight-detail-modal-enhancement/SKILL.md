---
name: Flight Detail Modal Enhancement
description: Show detailed aircraft information in a modal when users click on a flight marker or list item
source: auto-skill
extracted_at: '2026-06-12T19:39:02.533Z'
---
<markdown body>

## Context
This skill applies when implementing interactive aircraft detail views on ADS-B tracking dashboards. It enhances user experience by replacing simple map markers or list items with a rich modal that displays comprehensive flight telemetry.

## Procedure Approach
### 1. UI/UX Design
- **Modal Structure**: Add hidden overlay with Tailwind classes for backdrop blur and rounded glass-card design
  ```html
  <div id="flight-modal" class="fixed inset-0 z-50 flex items-center justify-center p-4 hidden">
    <div class="relative w-full max-w-lg glass-card-dark rounded-2xl p-6 border border-cyan-500/30 shadow-2xl scale-95 opacity-0 transition-all duration-300">
      <!-- Close button, header, data grid, position, timestamp, close handler -->
      ... (full implementation from current code) ...
    </div>
  </div>
  ```

### 2. Data Population
- Extract key fields from aircraft object: flight number, ICAO, altitude, speed, heading, vertical_rate, lat/lon, timestamp
- Format values appropriately:
  - Altitude with progress bar visualization
  - Speed with progress bar visualization  
  - Heading with directional arrow indicator
  - Vertical rate with climb/descend/d level indicators
  - Lat/Lon coordinates with 4-decimal precision
  - Timestamp with consistent time format

### 3. Click Interaction
- **Map Marker Click**: Replace popup opening with `openFlightModal(ac)` call
- **List Item Click**: Bind click handler to trigger `openFlightModal(ac)`
- Pass the full aircraft object to modal for data population

### 4. Animation & UX
- **Entry Animation**: Scale-95 to scale-100 with opacity transition
- **Close Behavior**: Reverse animation before hidden state
- **Accessibility**: Add Escape key handler, click-outside-to-close, aria-labels

### 5. Real-time Updates
- Maintain reference to currently opened aircraft (`modalAircraftData`)
- Re-populate modal when same aircraft updates arrive via `aircraft_update` socket event

### 6. Styling Details
- Use Tailwind gradient backgrounds for status bars (orange for altitude, green for speed)
- Fly icon rotation based on heading value
- Responsive grid layout (2 columns on desktop, 1 on mobile)
- Glass-morphism design with backdrop blur for modern aesthetic

## 7. API Requirements
- No additional backend routes required (uses existing `/api/aircraft` socket data)
- Ensure Socket.IO emits complete aircraft objects with all needed fields
- Verify modal updates correctly when live data changes

## 8. Testing Checklist
- [ ] Click map marker → opens modal with correct data
- [ ] Click list item → opens modal with correct data
- [ ] Close modal via X button, backdrop click, or Escape key
- [ ] Modal updates when aircraft telemetry refreshes
- [ ] Animation plays correctly on open/close
- [ ] Responsive layout on mobile (single column) and desktop (two-column)
- [ ] All sensitive data properly sanitized (no HTML injection)

## 9. Variation Patterns
- **Lightweight Version**: Only alt/speed/heading without bars
- **Full-screen Mode**: Expand modal for presentation mode
- **Historical Data Toggle**: Add button to view past positions
- **Photo Gallery Integration**: Show aircraft photo if available

## When to Apply
- When enhancing aircraft tracking dashboards for operational monitoring
- When users need more than basic location information
- When replacing simple UI elements with rich interactive components
- When maintaining consistency with other dashboard modals

</markdown body>
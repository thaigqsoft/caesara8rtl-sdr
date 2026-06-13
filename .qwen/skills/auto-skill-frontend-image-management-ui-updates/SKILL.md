---
name: Frontend Image Management UI Updates
description: Guide for adding delete functionality and lightbox previews to image galleries via RESTful APIs and frontend modals
source: auto-skill
extracted_at: '2026-06-12T19:21:15.931Z'
---

<markdown body>

## Context
This skill applies when implementing image management features on NOAA or similar satellite data dashboards requiring:
- Delete functionality for captured images
- Lightbox/modal previews on image click
- RESTful DELETE endpoints
- Safe-frontend confirmation flows

## Procedure Approach
### 1. Backend Preparation
- **REST Endpoint**: Add `@app.route('/api/noaa/images/<int:image_id>', methods=['DELETE'])` 
  - Accept ID parameter
  - Delete DB record via `delete_noaa_capture()`
  - Remove physical file from filesystem
  - Return JSON status response

### 2. Frontend Implementation
- **Modal Structure**: Add hidden overlay div with close button and full-size image container
  ```html
  <div id="lightbox" class="fixed inset-0 z-50 hidden bg-black/90 backdrop-blur-sm flex items-center justify-center">
    <button onclick="closeLightbox()" class="absolute top-4 right-4 ...">&times;</button>
    <img id="lightbox-img" class="max-w-[95vw] ...">  
  </div>
  ```

- **Image Grid Updates**: Modify `loadImages()` to:
  ```javascript
  grid.innerHTML = images.map(img => `
    <div class="glass-card ... relative group">
      <div class="aspect-square ... cursor-pointer" onclick="openLightbox('${src}')">
        <img ... onerror="...">
      </div>
      <button onclick="deleteImage(${id}, '${src}')" class="absolute top-1 right-1 ...">🗑️</button>
    </div>`
  ```

- **Confirmation Flow**: Implement `deleteImage()` with user confirmation:
  ```javascript
  async function deleteImage(id, src) {
    if (!confirm('🗑️ Delete this image?')) return;
    const response = await fetch(`/api/noaa/images/${id}`, { method: 'DELETE' });
    // Handle response
  }
  ```

### 3. API Improvement
- Ensure DELETE endpoint returns proper HTTP status codes:
  - `200 OK` for success
  - `404 Not Found` for missing images
  - `500` with error details on failure

### 4. Server Management
- Always restart server after API changes
- Verify all routes work via curl:
  ```bash
  curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/history
  curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/api/noaa/images/<id>
  ```

## Key Learnings
- **Testing Flow**: Use dedicated test endpoint (`/socket-test`) to verify Socket.IO connectivity before frontend changes
- **Modal UX**: Always include keyboard escape handling and click-outside-to-close functionality
- **Error Handling**: Provide specific error messages for different failure states (file not found, deletion failed)
- **Route Verification**: Check all new routes in dev environment before production deployment

## When to Apply
- When adding image galleries with management features
- When implementing RESTful delete operations
- When building confirmation flows with modal previews
- When extending existing dashboard features

</markdown body>
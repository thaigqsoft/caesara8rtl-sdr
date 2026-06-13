---
name: rtl-sdr-telegram-notifications
description: Add Telegram notifications for ISS alerts and system events
source: auto-skill
extracted_at: '2026-06-13T04:34:31.575Z'
---

## Overview
This skill implements Telegram bot integration for real-time notifications in the RTL-SDR Advanced system. It provides automated alerts for critical events including ISS passes, NOAA satellite receptions, and system startups.

## Key Features Implemented

### 1. Telegram Bot Configuration
- **Bot Token**: `8292235735:AAEwhwwnrhqCzNLFm1zQc8yLp4mDXe5hDqk`
- **Chat ID**: `1316131695`
- **Message Format**: HTML-parsed messages with emoji-enhanced content

### 2. Notification Types
| Type | Trigger Condition | Content Highlights |
|------|-------------------|-------------------|
| **Startup Alert** | System initialization | Server IP, available services, status |
| **ISS Reminder** | 10 minutes before pass | Time, elevation, visibility status |
| **ISS Alert** | During pass | Real-time passing information |
| **NOAA Alert** | Satellite reception | Satellite name, reception time, elevation |
| **System Status** | Periodic updates | Component health, operational status |

### 3. Technical Implementation
- **Module**: `telegram_notify.py` (self-contained notification utilities)
- **Integration**: Direct import into `app.py` backend
- **Dependencies**: `requests` library (installed via pip)
- **Scheduler**: Background thread for periodic ISS reminder checks
- **API Endpoints**: Added `/api/telegram/test` for manual testing

### 4. Error Handling & Reliability
- Comprehensive error catching with console logging
- Duplicate notification prevention using `_notified_iss_passes` tracking
- Graceful degradation if Telegram services are unavailable
- Startup validation with test message sending

## Setup & Deployment

### Prerequisites
1. Flask application running on port 8080
2. PM2 process manager managing the service
3. Python virtual environment with required packages

### Installation Steps
1. Copy `telegram_notify.py` to backend directory
2. Update `app.py` to import notification module
3. Install `requests` library in virtual environment
4. Restart PM2 process: `pm2 restart rtl-sdr-advanced`
5. Verify startup notification arrives

### Verification
- Check PM2 logs for "✅ [Telegram] ส่งสำเร็จ"
- Send test notification via `POST /api/telegram/test`
- Verify ISS reminder and alert messages appear in Telegram

## Success Indicators
- ✅ Telegram messages delivered with proper formatting
- ✅ ISS alerts sent 10 minutes before scheduled pass
✅ System startup notification received within 5 seconds
- Normal operation of all other RTL-SDR features unaffected
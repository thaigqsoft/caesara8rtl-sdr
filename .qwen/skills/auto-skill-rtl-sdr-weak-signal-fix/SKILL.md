---
name: rtl-sdr-weak-signal-fix
description: Software compensation for weak NOAA signals without antenna upgrades.
source: auto-skill
extracted_at: '2026-06-12T19:29:16.966Z'
---

**Problem**  
NOAA APT satellite images require a strong signal. Upgrading the physical antenna is often impossible on portable setups, so we compensate purely in software.

**Solution Overview**  
Three complementary software techniques are applied:

1. **PPM Calibration**  
   - Use `rtl_test -p` to measure crystal oscillator drift (±50‑100 PPM typical).  
   - Store the offset and apply it to every `rtl_fm` capture (`--ppm <value>`).  
   - One‑time calibration; the drift is stable for weeks.

2. **Gain Optimization**  
   - Provide both **auto‑gain** (omit `-g` flag) and **fixed‑gain** (0‑49 dB) options.  
   - Auto‑gain prevents overload when the signal is strong; fixed‑gain can be selected for consistent amplification when the signal is weak.

3. **Bandpass Filter + Envelope Detection**  
   - When the “Signal Boost” toggle is enabled, apply a 4th‑order Butterworth bandpass (1700‑3100 Hz) centered on the APT sub‑carrier (~2400 Hz).  
   - Follow with an envelope detector (rectifier + low‑pass ~800 Hz) to isolate the AM carrier before decoding.  
   - This removes out‑of‑band noise and improves decode success on marginal signals.

**Implementation Details**  

- **Backend (`app.py`)** – Added `NOAA_CONFIG_PATH`, `load_noaa_config()`, `save_noaa_config()`, and `calibrate_ppm_rtl()` functions. New API endpoints:  
  - `GET /api/noaa/settings` – returns current PPM offset, gain mode, boost state.  
  - `POST /api/noaa/settings` – persists user changes.  
  - `POST /api/noaa/calibrate` – triggers PPM calibration via `rtl_test -p` and stores the result.

- **Receiver Script (`noaa_receiver.py`)** – Updated CLI args to accept `--ppm`, `--gain`, and `--boost`. When `--gain` is omitted the `-g` flag is not passed, enabling auto‑gain. When `--boost` is set the script adds the bandpass filter and envelope detection pipeline using SciPy.

- **Frontend (`noaa.html`)** – Added a “Signal Settings” panel in the satellite column:  
  - PPM display with “Calibrate” button (runs calibration and shows status).  
  - Gain slider (0‑49 dB) with an “Auto‑Gain” checkbox.  
  - Toggle switch for “Signal Boost” (enables bandpass + envelope).  
  - Save button writes the current configuration to `config/noaa_settings.json` for persistence across server restarts.

- **Persistence** – All user‑adjusted values (PPM offset, gain, boost) are stored in `config/noaa_settings.json` and restored on server start, ensuring the software setup survives restarts.

**Result**  
Weak signals that previously yielded garbled or no images can now be decoded reliably through these software adjustments. No hardware modifications are required, and the entire workflow is exposed via a user‑friendly UI on the NOAA page.

**When to Apply**  
- The user reports “signal too weak” or sees “No signal captured” errors.  
- Operating in environments where the antenna cannot be raised or extended.  
- Any scenario where software‑only compensation is desired to improve reception.

**References**  
- `rtl_test -p` documentation for PPM measurement.  
- Butterworth filter design for APT bandpass (1700‑3100 Hz).  
- Envelope detection technique for AM demodulation.  
- Flask‑SocketIO integration for real‑time UI updates.
#!/usr/bin/env python3
"""
NOAA APT Satellite Image Receiver
พัฒนาโดย แพรวา (Praewa) - AI Assistant

รับสัญญาณดาวเทียม NOAA ผ่าน RTL-SDR และถอดรหัส APT เป็น PNG
วิธีใช้: python3 noaa_receiver.py --freq 137912500 --output /path/to/output.png
"""

import os
import sys
import subprocess
import argparse
import tempfile
from datetime import datetime

def run_rtl_fm(frequency, duration=60, output_wav=None, ppm=0, gain=None):
    """
    รับสัญญาณ NOAA ด้วย rtl_fm
    คืนค่า path ของไฟล์ WAV
    """
    if output_wav is None:
        output_wav = f'/tmp/noaa_capture_{datetime.now().strftime("%Y%m%d_%H%M%S")}.wav'

    # NOAA APT parameters
    cmd = [
        'rtl_fm',
        '-f', str(frequency),
        '-s', '60000',
        '-r', '11025',
        '-E', 'wav',
        '-p', str(ppm),
        '-E', 'deemp',
        '-F', '9',
    ]
    if gain is not None:
        cmd += ['-g', str(gain)]
    cmd.append(output_wav)

    print(f"📡 กำลังรับสัญญาณ NOAA ที่ {(frequency/1e6):.3f} MHz (PPM={ppm})")
    print(f"⏱️  ระยะเวลา: {duration} วินาที")
    print(f"💾 บันทึกไว้ที่: {output_wav}")
    print(f"🔧 คำสั่ง: {' '.join(cmd)}")

    try:
        # รันพร้อม timeout
        result = subprocess.run(cmd, timeout=duration + 10, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"⚠️  rtl_fm warning: {result.stderr}")
        return output_wav
    except subprocess.TimeoutExpired:
        print("⏰ หมดเวลารับสัญญาณ")
        return output_wav
    except FileNotFoundError:
        print("❌ rtl_fm ไม่พบ! ติดตั้งด้วย: brew install rtl-sdr")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def decode_apt_simple(wav_file, output_png, boost=False):
    """
    ถอดรหัส APT แบบง่าย (ไม่ซับซ้อนมาก)
    ใช้ scipy signal processing
    """
    try:
        from scipy.io import wavfile
        from scipy import signal
        import numpy as np
        from PIL import Image

        print(f"🔧 กำลังถอดรหัส APT: {wav_file}")

        # อ่านไฟล์ WAV
        sample_rate, data = wavfile.read(wav_file)
        print(f"📊 Sample rate: {sample_rate} Hz, Samples: {len(data)}, Boost={boost}")

        # ปรับให้เป็น mono และ normalized
        if len(data.shape) > 1:
            data = data[:, 0]  # เอา channel แรก

        # Normalized to -1.0 ~ 1.0
        if data.dtype == np.int16:
            data = data.astype(np.float32) / 32768.0

        # BOOST MODE: ใส่ bandpass filter เพื่อลด noise
        if boost:
            try:
                from scipy.signal import butter, sosfiltfilt
                # APT subcarrier ~2400 Hz, bandwidth ~1500 Hz
                low = 1700.0
                high = 3100.0
                nyq = 0.5 * sample_rate
                sos = butter(4, [low / nyq, high / nyq], btype='band', output='sos')
                data = sosfiltfilt(sos, data)
                # Envelope detection: rectifier + lowpass
                data = np.abs(data)
                sos_lp = butter(4, 800.0 / nyq, btype='low', output='sos')
                data = sosfiltfilt(sos_lp, data)
                print(f"🔊 [Boost] Applied bandpass filter ({low}-{high} Hz) + envelope")
            except Exception as e:
                print(f"⚠️ [Boost] Filter error (continuing without boost): {e}")

        # APT line rate: 2 บรรทัด/วินาที
        # แต่ละบรรทัดมี 2080 pixels
        # sample_rate = 11025 Hz
        # samples_per_line = 11025 / 2 = 5512.5 ≈ 5512
        samples_per_line = int(sample_rate / 2)

        # คำนวณจำนวนบรรทัด
        num_lines = len(data) // samples_per_line
        print(f"📐 บรรทัดที่พบ: {num_lines}")

        if num_lines < 10:
            print("⚠️  สัญญาณอ่อนเกินไป ไม่สามารถถอดรหัสได้")
            return False

        # สร้างภาพ
        # APT มี 2 channel (A และ B) แต่ละ channel ~1040 pixels
        # รวม sync pulse + telemetry
        # สร้างภาพ grayscale ขนาด num_lines x 2080
        img_width = 2080
        img_height = min(num_lines, 2000)  # จำกัดไม่เกิน 2000 บรรทัด

        image = np.zeros((img_height, img_width), dtype=np.uint8)

        for line in range(img_height):
            start = line * samples_per_line
            end = start + samples_per_line
            line_data = data[start:end]

            # Resample จาก 5512 samples → 2080 pixels
            if len(line_data) > 100:
                resampled = signal.resample(line_data, img_width)
                # แปลงเป็น 0-255
                resampled = (resampled - np.min(resampled)) / (np.max(resampled) - np.min(resampled) + 1e-10)
                image[line, :] = (resampled * 255).astype(np.uint8)

        # บันทึกเป็น PNG
        img = Image.fromarray(image, mode='L')
        img.save(output_png)
        print(f"✅ บันทึกภาพสำเร็จ: {output_png}")
        print(f"📐 ขนาดภาพ: {img_width}x{img_height}")

        return True

    except ImportError as e:
        print(f"❌ ต้องติดตั้ง library: {e}")
        print("   pip install scipy Pillow numpy")
        return False
    except Exception as e:
        print(f"❌ Decode error: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_error_image(output_png, message="No signal"):
    """สร้างภาพ placeholder เมื่อไม่มีสัญญาณ"""
    try:
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new('RGB', (1040, 800), color='#1a1a2e')
        draw = ImageDraw.Draw(img)

        # ข้อความ
        draw.text((520, 300), message, fill='#ff6b6b', anchor='mm', font_size=30)
        draw.text((520, 350), "NOAA APT Decoder", fill='#4ecdc4', anchor='mm', font_size=20)
        draw.text((520, 400), "ระบบรับสัญญาณดาวเทียม", fill='#95e1d3', anchor='mm', font_size=16)

        # วาดเส้นตาราง
        for y in range(0, 800, 100):
            draw.line([(0, y), (1040, y)], fill='#16213e', width=1)
        for x in range(0, 1040, 100):
            draw.line([(x, 0), (x, 800)], fill='#16213e', width=1)

        img.save(output_png)
        return True
    except Exception as e:
        print(f"Error creating error image: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='NOAA APT Satellite Receiver')
    parser.add_argument('--freq', '-f', type=int, default=137912500,
                        help='Frequency in Hz (default: 137912500 = NOAA 15)')
    parser.add_argument('--duration', '-d', type=int, default=60,
                        help='Capture duration in seconds (default: 60)')
    parser.add_argument('--output', '-o', type=str, required=True,
                        help='Output PNG file path')
    parser.add_argument('--ppm', type=int, default=0,
                        help='RTL-SDR PPM correction (default: 0)')
    parser.add_argument('--gain', type=int, default=None,
                        help='RTL-SDR gain in dB (omit for auto-gain)')
    parser.add_argument('--boost', action='store_true',
                        help='Enable bandpass filter for weak signal')
    parser.add_argument('--no-receive', action='store_true',
                        help='Skip receiving, just decode existing WAV')
    parser.add_argument('--wav', type=str,
                        help='Input WAV file (skip rtl_fm)')

    args = parser.parse_args()

    print("=" * 60)
    print("🛰️  NOAA APT Satellite Image Receiver")
    print("=" * 60)

    # ถ้ามี wav file อยู่แล้ว ให้ถอดรหัสเลย
    if args.wav:
        if os.path.exists(args.wav):
            decode_apt_simple(args.wav, args.output, boost=args.boost)
        else:
            print(f"❌ WAV file not found: {args.wav}")
            create_error_image(args.output, "WAV file not found")
        return

    # รับสัญญาณ
    if not args.no_receive:
        wav_file = run_rtl_fm(args.freq, args.duration, ppm=args.ppm, gain=args.gain)
        if wav_file is None:
            print("❌ ไม่สามารถรับสัญญาณได้")
            create_error_image(args.output, "RTL-SDR not available")
            return

        # รอให้ไฟล์สร้างเสร็จ
        import time
        for _ in range(30):
            if os.path.exists(wav_file) and os.path.getsize(wav_file) > 1000:
                break
            time.sleep(1)

        if not os.path.exists(wav_file) or os.path.getsize(wav_file) < 1000:
            print("❌ ไฟล์ WAV ไม่สมบูรณ์")
            create_error_image(args.output, "No signal captured")
            return
    else:
        wav_file = None

    # ถอดรหัส
    if wav_file and os.path.exists(wav_file):
        success = decode_apt_simple(wav_file, args.output, boost=args.boost)
        if not success:
            create_error_image(args.output, "Decode failed")
    else:
        create_error_image(args.output, "No WAV file")

    # Cleanup temp file
    if wav_file and '/tmp/' in wav_file:
        try:
            os.remove(wav_file)
            print(f"🗑️  ลบไฟล์ชั่วคราว: {wav_file}")
        except:
            pass

    print("=" * 60)
    print("✅ เสร็จสิ้น!")
    print("=" * 60)

if __name__ == '__main__':
    main()

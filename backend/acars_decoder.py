#!/usr/bin/env python3
"""
ACARS Decoding Module
ตีดตามข้ อ ความ ACARS จากเครื่ อ งบิ น (131.550 MHz)
"""

import random
from datetime import datetime, timedelta

# ACARS Messages Database
ACARS_MESSAGES = [
    {
        'label': 'H1',
        'message': 'N234UA POSN VTDH 1345N 10052E 1730 350 450 35000 14',
        'aircraft': 'N234UA',
        'type': 'Position Report',
        'frequency': 131.550
    },
    {
        'label': 'B6',
        'message': 'THA456 OUT VTBS 0825',
        'aircraft': 'HS-TKF',
        'type': 'Out of Gate',
        'frequency': 131.550
    },
    {
        'label': 'B6',
        'message': 'TGW123 OFF VTBS 0915',
        'aircraft': '9V-TGW',
        'type': 'Takeoff',
        'frequency': 131.550
    },
    {
        'label': 'B6',
        'message': 'NOK888 ON VTSP 1045',
        'aircraft': 'HS-DBK',
        'type': 'Landing',
        'frequency': 131.550
    },
    {
        'label': 'B6',
        'message': 'AXQ789 IN VTBD 1130',
        'aircraft': 'HS-AXQ',
        'type': 'In Gate',
        'frequency': 131.550
    },
    {
        'label': 'H1',
        'message': 'SIA789 POSN WMKK 1420N 10170E 1830 270 480 38000 28',
        'aircraft': '9V-SIA',
        'type': 'Position Report',
        'frequency': 131.550
    },
    {
        'label': 'B6',
        'message': 'QFA82 OUT YSSY 0630',
        'aircraft': 'VH-OQA',
        'type': 'Out of Gate',
        'frequency': 131.550
    },
    {
        'label': 'H1',
        'message': 'UAE343 POSN OMDB 2515N 05525E 2100 090 520 41000 45',
        'aircraft': 'A6-EUA',
        'type': 'Position Report',
        'frequency': 131.550
    },
]

# ACARS Message Types
MESSAGE_TYPES = {
    'H1': 'Position Report',
    'B6': 'Flight Phase',
    'B3': 'Engine Status',
    'B4': 'Weather Data',
    '5Z': 'Maintenance Alert',
    'SQ': 'Security',
    'PR': 'Pilot Report',
}

# Airports
AIRPORTS_ACARS = {
    'VTBS': 'Suvarnabhumi (BKK)',
    'VTBD': 'Don Mueang (DMK)',
    'VTSP': 'Phuket (HKT)',
    'VTCC': 'Chiang Mai (CNX)',
    'WMKK': 'Kuala Lumpur (KUL)',
    'WSSS': 'Singapore (SIN)',
    'YSSY': 'Sydney (SYD)',
    'OMDB': 'Dubai (DXB)',
    'RJTT': 'Tokyo Haneda (HND)',
    'RKSI': 'Seoul Incheon (ICN)',
}

def generate_mock_acars():
    """Generate mock ACARS messages"""
    messages = []
    
    for msg in ACARS_MESSAGES:
        # Add random time offset (within last 30 minutes)
        time_offset = random.randint(0, 30)
        timestamp = datetime.now() - timedelta(minutes=time_offset)
        
        messages.append({
            'label': msg['label'],
            'message': msg['message'],
            'aircraft': msg['aircraft'],
            'type': msg['type'],
            'type_desc': MESSAGE_TYPES.get(msg['label'], msg['type']),
            'frequency': msg['frequency'],
            'timestamp': timestamp.isoformat(),
            'timestamp_str': timestamp.strftime('%H:%M:%S'),
            'signal_strength': random.randint(40, 85),
            'error_count': random.randint(0, 3),
        })
    
    return sorted(messages, key=lambda x: x['timestamp'], reverse=True)


def decode_acars_message(raw_message):
    """Decode ACARS message content"""
    parts = raw_message.split()
    
    decoded = {
        'raw': raw_message,
        'flight': None,
        'airport': None,
        'time': None,
        'position': None,
        'altitude': None,
        'speed': None,
        'heading': None,
    }
    
    # Extract flight number
    for part in parts:
        if part.isalnum() and len(part) >= 3 and part[0].isalpha():
            decoded['flight'] = part
            break
    
    # Extract airport
    for part in parts:
        if part.isupper() and len(part) == 4:
            decoded['airport'] = part
            decoded['airport_name'] = AIRPORTS_ACARS.get(part, part)
            break
    
    # Extract time
    for part in parts:
        if part.isdigit() and len(part) == 4:
            decoded['time'] = part
            break
    
    # Extract position (lat/lon)
    for i, part in enumerate(parts):
        if 'N' in part or 'S' in part:
            try:
                lat = part.replace('N', '').replace('S', '')
                lon = parts[i+1].replace('E', '').replace('W', '') if i+1 < len(parts) else ''
                decoded['position'] = f"{lat}°{'N' if 'N' in part else 'S'}, {lon}°{'E' if 'E' in parts[i+1] else 'W'}"
            except:
                pass
            break
    
    # Extract altitude, speed, heading
    for i, part in enumerate(parts):
        if part.isdigit():
            val = int(part)
            if val > 1000 and val < 50000:
                decoded['altitude'] = val
            elif val > 100 and val < 600:
                decoded['speed'] = val
            elif val >= 0 and val <= 360:
                decoded['heading'] = val
    
    return decoded


def get_acars_stats():
    """Get ACARS statistics"""
    messages = generate_mock_acars()
    
    stats = {
        'total_messages': len(messages),
        'by_label': {},
        'by_type': {},
        'avg_signal': 0,
        'aircraft_count': len(set(m['aircraft'] for m in messages))
    }
    
    total_signal = 0
    for msg in messages:
        label = msg['label']
        stats['by_label'][label] = stats['by_label'].get(label, 0) + 1
        
        msg_type = msg['type']
        stats['by_type'][msg_type] = stats['by_type'].get(msg_type, 0) + 1
        
        total_signal += msg['signal_strength']
    
    if messages:
        stats['avg_signal'] = round(total_signal / len(messages), 1)
    
    return stats

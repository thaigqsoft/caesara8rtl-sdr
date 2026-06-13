#!/usr/bin/env python3
"""
AIS Ship Tracking Module
ตืดตามเรือจากสั ญญาณ AIS (162 MHz)
"""

import random
from datetime import datetime, timedelta

# AIS Ship Database - เรือท่ีมักพบในอ่าวไทยและอันดามัน
AIS_SHIPS = [
    {
        'mmsi': '567123456',
        'name': 'PACIFIC VOYAGER',
        'type': 'Cargo',
        'lat': 12.9236,
        'lon': 100.8756,
        'speed': 12.5,
        'course': 145,
        'heading': 147,
        'destination': 'BANGKOK',
        'eta': '2026-06-13 18:00',
        'length': 180,
        'width': 28,
        'draft': 8.5,
        'flag': 'TH'
    },
    {
        'mmsi': '413987654',
        'name': 'ORIENT STAR',
        'type': 'Tanker',
        'lat': 13.1563,
        'lon': 100.9234,
        'speed': 8.3,
        'course': 270,
        'heading': 268,
        'destination': 'SRIRACHA',
        'eta': '2026-06-13 22:30',
        'length': 220,
        'width': 32,
        'draft': 12.0,
        'flag': 'CN'
    },
    {
        'mmsi': '563214789',
        'name': 'SIAM PRINCESS',
        'type': 'Passenger',
        'lat': 12.6789,
        'lon': 100.9567,
        'speed': 18.2,
        'course': 35,
        'heading': 33,
        'destination': 'PATTAYA',
        'eta': '2026-06-13 16:00',
        'length': 150,
        'width': 22,
        'draft': 6.5,
        'flag': 'TH'
    },
    {
        'mmsi': '533456789',
        'name': 'MEKONG TRADER',
        'type': 'Cargo',
        'lat': 13.5234,
        'lon': 100.6123,
        'speed': 10.1,
        'course': 180,
        'heading': 182,
        'destination': 'LAEM CHABANG',
        'eta': '2026-06-14 06:00',
        'length': 165,
        'width': 25,
        'draft': 9.2,
        'flag': 'MY'
    },
    {
        'mmsi': '567891234',
        'name': 'GULF EXPLORER',
        'type': 'Tanker',
        'lat': 12.4567,
        'lon': 101.2345,
        'speed': 6.8,
        'course': 310,
        'heading': 312,
        'destination': 'MAP TA PHUT',
        'eta': '2026-06-13 20:00',
        'length': 195,
        'width': 30,
        'draft': 11.5,
        'flag': 'TH'
    },
    {
        'mmsi': '477654321',
        'name': 'HONG KONG EXPRESS',
        'type': 'Container',
        'lat': 13.8901,
        'lon': 100.7890,
        'speed': 14.6,
        'course': 90,
        'heading': 88,
        'destination': 'SINGAPORE',
        'eta': '2026-06-15 08:00',
        'length': 300,
        'width': 40,
        'draft': 13.0,
        'flag': 'HK'
    },
    {
        'mmsi': '567456123',
        'name': 'CHAO PHRAYA',
        'type': 'Cargo',
        'lat': 13.0123,
        'lon': 100.5678,
        'speed': 9.5,
        'course': 45,
        'heading': 47,
        'destination': 'BANGKOK',
        'eta': '2026-06-13 17:30',
        'length': 140,
        'width': 20,
        'draft': 7.0,
        'flag': 'TH'
    },
    {
        'mmsi': '512345678',
        'name': 'ANDAMAN PEARL',
        'type': 'Passenger',
        'lat': 7.8901,
        'lon': 98.3456,
        'speed': 20.3,
        'course': 220,
        'heading': 218,
        'destination': 'PHUKET',
        'eta': '2026-06-13 15:00',
        'length': 120,
        'width': 18,
        'draft': 5.5,
        'flag': 'TH'
    },
]

# ท่าเรือในไทย
THAI_PORTS = {
    'BANGKOK': {'name': 'ท่าเรือกรุงเทพ', 'lat': 13.7236, 'lon': 100.5678},
    'SRIRACHA': {'name': 'ท่าเรือศรีราชา', 'lat': 13.1563, 'lon': 100.9234},
    'LAEM CHABANG': {'name': 'ท่าเรือแหลมฉบัง', 'lat': 13.0833, 'lon': 100.8833},
    'MAP TA PHUT': {'name': 'ท่าเรือมาบตาพุด', 'lat': 12.6500, 'lon': 101.1833},
    'PATTAYA': {'name': 'ท่าเรือพัทยา', 'lat': 12.9236, 'lon': 100.8756},
    'PHUKET': {'name': 'ท่าเรือภูเก็ต', 'lat': 7.8901, 'lon': 98.3456},
    'SINGAPORE': {'name': 'ท่าเรือสิงคโปร์', 'lat': 1.2644, 'lon': 103.8224},
}

# ประเภทเรือ
SHIP_TYPES = {
    'Cargo': 'เรือสินค้า',
    'Tanker': 'เรือแทงก์เกอร์',
    'Passenger': 'เรือโดยสาร',
    'Container': 'เรือคอนเทนเนอร์',
    'Fishing': 'เรือประมง',
    'Tug': 'เรือลากจูง',
    'Military': 'เรือทหาร',
    'Pleasure': 'เรือยอร์ช',
}

def generate_mock_ais():
    """สร้างข้อมูล AIS จำลองพร้อบการเคลื่อนที่"""
    ships = []
    for ship in AIS_SHIPS:
        # เพิ่ม offset สุ่มให้เรือเคลื่อนที่
        lat_offset = random.uniform(-0.005, 0.005)
        lon_offset = random.uniform(-0.005, 0.005)
        speed_variation = random.uniform(-0.5, 0.5)
        
        ships.append({
            'mmsi': ship['mmsi'],
            'name': ship['name'],
            'type': ship['type'],
            'type_th': SHIP_TYPES.get(ship['type'], ship['type']),
            'lat': ship['lat'] + lat_offset,
            'lon': ship['lon'] + lon_offset,
            'speed': round(ship['speed'] + speed_variation, 1),
            'course': ship['course'],
            'heading': (ship['heading'] + random.randint(-3, 3)) % 360,
            'destination': ship['destination'],
            'destination_name': THAI_PORTS.get(ship['destination'], {}).get('name', ship['destination']),
            'eta': ship['eta'],
            'length': ship['length'],
            'width': ship['width'],
            'draft': ship['draft'],
            'flag': ship['flag'],
            'timestamp': datetime.now().isoformat(),
            'distance_to_port': calculate_distance(
                ship['lat'] + lat_offset,
                ship['lon'] + lon_offset,
                THAI_PORTS.get(ship['destination'], {}).get('lat', 0),
                THAI_PORTS.get(ship['destination'], {}).get('lon', 0)
            )
        })
    return ships


def calculate_distance(lat1, lon1, lat2, lon2):
    """คำนวณระยะทางระหว่ าง 2 จุด (km)"""
    from math import radians, sin, cos, sqrt, atan2
    
    R = 6371  # รัศมีโลก km
    
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    return round(R * c, 2)


def get_ship_type_thai(type_en):
    """แปลงประเภทเรือเปน็ ภาษาไทย"""
    return SHIP_TYPES.get(type_en, type_en)


def get_port_info(port_code):
    """ดึงข้อมูลท่าเรือ"""
    return THAI_PORTS.get(port_code, {'name': port_code, 'lat': 0, 'lon': 0})

import argparse
import json
import random
import struct
FRAME_ID = 801

def encode(rpm, speed, temp):
    if not (0 <= rpm <= 8000 and 0 <= speed <= 300 and (-40 <= temp <= 180)):
        raise ValueError('Value outside demonstration limits')
    return struct.pack('>HHh', rpm, round(speed * 10), round(temp * 10))

def decode(frame):
    if len(frame) != 6:
        raise ValueError('Invalid frame length')
    rpm, speed, temp = struct.unpack('>HHh', frame)
    return {'rpm': rpm, 'speed_kmh': speed / 10, 'coolant_c': temp / 10}

def simulate(count, seed=42):
    rng = random.Random(seed)
    for i in range(count):
        raw = encode(rng.randrange(700, 3500), rng.uniform(0, 110), rng.uniform(70, 95))
        yield {'sequence': i, 'can_id': hex(FRAME_ID), 'data': raw.hex().upper(), **decode(raw)}
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--count', type=int, default=10)
    a = p.parse_args()
    for f in simulate(a.count):
        print(json.dumps(f))

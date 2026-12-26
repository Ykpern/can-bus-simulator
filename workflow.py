"""Replay synthetic CAN frame records, decode valid messages, quarantine malformed payloads and aggregate speed/RPM/coolant statistics."""
from app import decode, encode, FRAME_ID

def run(data):
    valid = []
    invalid = []
    for index, frame in enumerate(data['frames']):
        try:
            if frame['id'] != FRAME_ID:
                raise ValueError('Unknown simulated frame ID')
            payload = bytes.fromhex(frame['hex'])
            record = decode(payload)
            if encode(record['rpm'], record['speed_kmh'], record['coolant_c']) != payload:
                raise ValueError('Out of model range')
            valid.append({'index': index, **record})
        except (ValueError, TypeError) as exc:
            invalid.append({'index': index, 'reason': str(exc)})
    return {'valid': valid, 'invalid': invalid, 'mean_speed': round(sum((r['speed_kmh'] for r in valid)) / len(valid), 2) if valid else None, 'max_rpm': max((r['rpm'] for r in valid), default=None)}

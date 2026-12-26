from can_codec import encode, decode, simulate
assert decode(encode(1500, 72.5, 88.1)) == {'rpm': 1500, 'speed_kmh': 72.5, 'coolant_c': 88.1}
assert len(list(simulate(4))) == 4
assert list(simulate(3)) == list(simulate(3))
print('3 checks passed')

# CAN Bus Data Simulator

Vehicle telemetry often arrives as compact frames rather than named measurements. This simulator demonstrates how a fixed binary layout can be decoded into understandable signal values.

[![Tests](https://github.com/Ykpern/can-bus-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/can-bus-simulator/actions/workflows/tests.yml)

## Quick start

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/can-bus-simulator.git
cd can-bus-simulator
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

Generate five fictional telemetry frames directly from the codec. This does not connect to a vehicle.

```sh
python can_codec.py --count 5
```

## Decode a known fictional frame layout

Two frames with the demonstration ID are decodable; a different ID and a short payload are rejected. The valid ratio is one half, and the accepted values yield a mean speed of 81.4 in the model.

`frames` supplies an integer ID and hexadecimal payload. The configured demo identifier is 801; this is not an OEM signal definition.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "frames": [
    {
      "id": 801,
      "hex": "05DC02D80370"
    },
    {
      "id": 801,
      "hex": "07D003840384"
    },
    {
      "id": 800,
      "hex": "0000"
    },
    {
      "id": 801,
      "hex": "11"
    }
  ]
}
```

- Average decoded speed: `81.4` (`mean_speed`)
- Maximum decoded engine RPM: `2000` (`max_rpm`)
- Fraction of decoded frames: `0.5` (`engineering_analysis.valid_ratio`)

## Validate header and payload before scaling

A fictional CAN ID carries six bytes encoding RPM, scaled speed and coolant temperature in big-endian order. The workflow separates accepted and malformed frames. Bus diagnostics groups identifiers, decodes configured frames and computes a valid frame ratio.

The six-byte representation is a project-specific synthetic layout. A frame ID determines which layout is expected, while length validation prevents reading incomplete fields; this is not an OEM signal database.

### Synthetic frame decoding

The diagnostic pass groups IDs, decodes only the configured demonstration identifier and records invalid frames separately.

```mermaid
flowchart TD
    START["Initialize frame counters"] --> A
    A["Frame ID and hexadecimal payload"] --> B["Increment identifier count"]
    B --> C{"Configured synthetic ID?"}
    C -->|No| X["Record unconfigured frame"]
    C -->|Yes| D{"Valid hex and six-byte length?"}
    D -->|No| X
    D -->|Yes| E["Unpack big-endian RPM, speed and coolant"]
    E --> F["Scale speed and temperature fields"]
    F --> G["Append decoded signal record"]
    X --> H{"More frames?"}
    G --> H
    H -->|Yes| A
    H -->|No| I["Calculate valid ratio and identifier inventory"]
```

### Source paths

- [`can_codec.py`](can_codec.py) — Decode fictional signal layout. Code: `encode`, `decode`, `simulate`.
- [`frame_session.py`](frame_session.py) — Telemetry diagnostics (scenario orchestration). Code: `base_run`, `run`.
- [`bus_diagnostics.py`](bus_diagnostics.py) — Inventory frame IDs and errors. Code: `analyze`.

## Try another case

Alter the identifier or supply an incorrectly sized sample payload and inspect the invalid-frame results.

## Check the implementation

Core checks: Encode/decode round trip, deterministic simulation and requested count.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_can_codec.py
python test_frame_session.py
python test_server.py
python test_bus_diagnostics.py
python test_client.py
python test_batch_runner.py
```

[`test_bus_diagnostics.py`](test_bus_diagnostics.py) checks the sample invariants, including:

```python
self.assertEqual(len(report['invalid']), 2)
self.assertEqual(report['frame_ids']['801'], 3)
```

## Known limitations

The frame format is synthetic and offline. It does not connect to a vehicle bus or implement CAN protocol timing, DBC libraries or transmission.

Further work: Extend with a documented simulated bus scheduler and more synthetic message types.

<details>
<summary>HTTP and batch tools — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

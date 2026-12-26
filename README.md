# CAN Bus Data Simulator

[![Tests](https://github.com/Ykpern/can-bus-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/can-bus-simulator/actions/workflows/tests.yml)

Vehicle telemetry often arrives as compact frames rather than named measurements. This simulator demonstrates how a fixed binary layout can be decoded into understandable signal values.

## How it works

A fictional CAN ID carries six bytes encoding RPM, scaled speed and coolant temperature in big-endian order. The workflow separates accepted and malformed frames. Bus diagnostics groups identifiers, decodes configured frames and computes a valid frame ratio.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/can-bus-simulator.git
cd can-bus-simulator
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

Generate five fictional telemetry frames directly from the codec. This does not connect to a vehicle.

```sh
python can_codec.py --count 5
```

## Input and sample results

`frames` supplies an integer ID and hexadecimal payload. The configured demo identifier is 801; this is not an OEM signal definition.

| Field | Shape in the fixture |
| --- | --- |
| `frames` | array (4 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `mean_speed` | Average decoded speed | `81.4` |
| `max_rpm` | Maximum decoded engine RPM | `2000` |
| `engineering_analysis.valid_ratio` | Fraction of decoded frames | `0.5` |

The `engineering_analysis` section comes from `bus_diagnostics.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Alter the identifier or supply an incorrectly sized sample payload and inspect the invalid-frame results.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`can_codec.py`](can_codec.py) | Decode fictional signal layout. |
| [`frame_session.py`](frame_session.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`bus_diagnostics.py`](bus_diagnostics.py) | Inventory frame IDs and errors. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Encode/decode round trip, deterministic simulation and requested count.

The scenario and `bus_diagnostics.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_bus_diagnostics.py`](test_bus_diagnostics.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(len(report['invalid']), 2)
self.assertEqual(report['frame_ids']['801'], 3)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_can_codec.py
python test_frame_session.py
python test_server.py
python test_bus_diagnostics.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The frame format is synthetic and offline. It does not connect to a vehicle bus or implement CAN protocol timing, DBC libraries or transmission.

A natural next step would be to extend with a documented simulated bus scheduler and more synthetic message types.

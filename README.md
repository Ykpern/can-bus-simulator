# CAN Bus Data Simulator

Generate and decode synthetic CAN messages for engine RPM, speed and coolant temperature using a fictional frame layout. No real vehicle connection or control.

## Run

```sh
python app.py --count 5
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Telematics frame encoding

Pack fictional engine telemetry into six binary bytes, then decode the fields with a fixed big-endian layout.

## Data contract and behavior

Frame ID 0x321 is a fictional demo identifier. Payload fields are RPM, tenths of km/h and tenths of degrees Celsius.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Encode/decode round trip, deterministic simulation and requested count.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Extend with a documented simulated bus scheduler and more synthetic message types.

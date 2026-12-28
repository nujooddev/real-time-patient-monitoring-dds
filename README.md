# Real-Time Patient Monitoring Using RTI Connext DDS

An academic distributed patient-monitoring prototype developed for COE427 Distributed Computing.

## Features

- Simulated sensors publish patient vital signs
- Central server receives and stores readings in CSV format
- Healthcare providers use DDS content filtering
- Abnormal vital signs generate alerts
- Reliable DDS communication with history and resource limits
- Multiple sensors and healthcare providers
- Runtime participant joining and leaving

## Technologies

- Python
- RTI Connext DDS
- DDS Publish–Subscribe Communication
- IDL
- CSV Storage

## Project Components

- `sensor.py` — simulates and publishes patient vital signs
- `central_server.py` — receives, processes, stores, and republishes readings
- `healthcare_provider.py` — monitors a selected patient
- `patient_vitals.idl` — defines the DDS data type
- `generated/patient_vitals.py` — generated Python type support

## Running the Project

Start the central server:

```bash
python3 central_server.py
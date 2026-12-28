# Real-Time Patient Monitoring Using RTI Connext DDS

An academic distributed patient-monitoring prototype developed for COE427 Distributed Computing using Python and RTI Connext DDS.

## Overview

The system simulates patient sensors that publish vital signs through DDS. A central server receives and stores the readings, detects abnormal values, and republishes patient data to healthcare providers. Providers use DDS content filtering to monitor only their selected patient.

## Architecture

```text
Sensors → Central Server → Healthcare Providers
              ↓
       CSV Storage and Alerts

Features
- Simulated sensors publish patient vital signs
- Central server receives and processes DDS data
- Patient readings are stored in CSV format
- Abnormal vital signs generate alerts
- Healthcare providers use patient-ID content filtering
- Multiple sensors and healthcare providers are supported
- Reliable DDS communication with history and resource limits
- Runtime participant joining and leaving through DDS discovery
Technologies
- Python 3
- RTI Connext DDS
- DDS Publish–Subscribe Communication
- IDL
- CSV Storage
Project Components
- sensor.py — simulates and publishes patient vital signs
- central_server.py — receives, processes, stores, and republishes readings
- healthcare_provider.py — monitors a selected patient
- patient_vitals.idl — defines the DDS data type
- generated/patient_vitals.py — generated Python type support
- patient_vitals.csv — stores received patient readings
- MiniProject2_Report.docx — project report
Requirements
- Python 3
- RTI Connext DDS
- RTI Connext DDS Python API
- A valid RTI Connext license
Running the Project
Set the RTI license path:
export RTI_LICENSE_FILE="/path/to/rti_license.dat"

Navigate to the project directory:
cd COE427-MiniProject2

1. Start the Central Server
Open a terminal and run:
python3 central_server.py

2. Start Sensor 1
Open a new terminal and run:
export RTI_LICENSE_FILE="/path/to/rti_license.dat"
cd COE427-MiniProject2
python3 sensor.py --sensor-id Sensor-1 --patient-id Patient-101

3. Start Sensor 2
Open another terminal and run:
export RTI_LICENSE_FILE="/path/to/rti_license.dat"
cd COE427-MiniProject2
python3 sensor.py --sensor-id Sensor-2 --patient-id Patient-102

4. Start Healthcare Provider 1
Open another terminal and run:
export RTI_LICENSE_FILE="/path/to/rti_license.dat"
cd COE427-MiniProject2
python3 healthcare_provider.py \
  --provider-id Doctor-1 \
  --patient-id Patient-101

5. Start Healthcare Provider 2
Open another terminal and run:
export RTI_LICENSE_FILE="/path/to/rti_license.dat"
cd COE427-MiniProject2
python3 healthcare_provider.py \
  --provider-id Doctor-2 \
  --patient-id Patient-102

Press Ctrl+C to stop any participant.
DDS Quality of Service
The project configures DDS communication using:
- Reliable reliability
- KEEP_LAST history
- History depth of 10
- Maximum samples of 100
- UDPv4 transport
Patient Filtering
Each healthcare provider creates a DDS content-filtered topic using the selected patient ID.

For example, Doctor-1 receives readings for Patient-101, while Doctor-2 receives readings for Patient-102.
Data Flow
1. Sensors generate simulated patient vital signs.
2. Sensors publish the readings using DDS.
3. The central server receives the readings.
4. The central server stores the data in patient_vitals.csv.
5. The central server detects abnormal vital signs.
6. The central server republishes the readings.
7. Healthcare providers receive only the readings matching their patient filter.
License and Security
RTI license files and other sensitive files are excluded from the repository using .gitignore.

A valid RTI Connext DDS license is required to run the project.

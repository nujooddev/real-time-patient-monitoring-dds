"""
COE 427 - Distributed Computing
Mini Project 2: Real-Time Patient Monitoring using DDS

Contributor:
    Najud H. AlMahfoz

This program simulates a medical sensor. It generates patient vital signs
and publishes them on the PatientVitalSigns DDS topic.

Example:
    python3 sensor.py --sensor-id Sensor-1 --patient-id Patient-101
"""

from __future__ import annotations

import argparse
import random
import sys
import time
from pathlib import Path

import rti.connextdds as dds


# Add the directory containing the RTI-generated Python type support.
GENERATED_DIRECTORY = Path(__file__).resolve().parent / "generated"
sys.path.insert(0, str(GENERATED_DIRECTORY))

import patient_vitals  # noqa: E402  (must be imported after sys.path update)


DOMAIN_ID = 0
TOPIC_NAME = "PatientVitalSigns"


def create_sample(patient_id: str, sensor_id: str):
    """Create one simulated patient vital-sign sample.

    Most values represent normal readings. Occasionally, an abnormal value
    is generated so that the central server can demonstrate alert handling.
    """

    sample = patient_vitals.PatientMonitoring.PatientVitalSigns()
    sample.patient_id = patient_id
    sample.sensor_id = sensor_id
    sample.timestamp_ms = int(time.time() * 1000)

    # Generate mostly normal readings with a small chance of an alert value.
    sample.heart_rate_bpm = random.choice(
        [random.uniform(60, 100), random.uniform(40, 48), random.uniform(125, 145)]
    )
    sample.systolic_pressure_mmhg = random.choice(
        [random.randint(110, 130), random.randint(145, 170)]
    )
    sample.diastolic_pressure_mmhg = random.randint(65, 100)
    sample.oxygen_saturation_percent = random.choice(
        [random.uniform(95, 100), random.uniform(85, 91)]
    )
    return sample


def publish_readings(sensor_id: str, patient_id: str, interval: float) -> None:
    """Create DDS entities and publish samples until interrupted."""

    # The default participant configuration allows DDS discovery to find the
    # central server dynamically at runtime.
    participant_qos = dds.DomainParticipantQos()
    participant_qos.transport_builtin.mask = dds.TransportBuiltinMask.UDPv4

    participant = dds.DomainParticipant(DOMAIN_ID, participant_qos)
    topic = dds.Topic(
        participant,
        TOPIC_NAME,
        patient_vitals.PatientMonitoring.PatientVitalSigns,
    )
    publisher = dds.Publisher(participant)
    writer_qos = dds.DataWriterQos()
    writer_qos.reliability.kind = dds.ReliabilityKind.RELIABLE
    writer_qos.history.kind = dds.HistoryKind.KEEP_LAST
    writer_qos.history.depth = 10
    writer_qos.resource_limits.max_samples = 100

    writer = dds.DataWriter(publisher, topic, writer_qos)

    print(f"[{sensor_id}] Started for {patient_id}.")
    print(f"[{sensor_id}] Publishing on topic '{TOPIC_NAME}'. Press Ctrl+C to stop.")

    try:
        while True:
            sample = create_sample(patient_id, sensor_id)
            writer.write(sample)
            print(
                f"[{sensor_id}] Published {patient_id}: "
                f"HR={sample.heart_rate_bpm:.1f} bpm, "
                f"BP={sample.systolic_pressure_mmhg}/"
                f"{sample.diastolic_pressure_mmhg} mmHg, "
                f"SpO2={sample.oxygen_saturation_percent:.1f}%"
            )
            time.sleep(interval)
    except KeyboardInterrupt:
        print(f"\n[{sensor_id}] Leaving the DDS system.")
    finally:
        # Deleting the participant also deletes its child DDS entities.
        participant.close()


def parse_arguments() -> argparse.Namespace:
    """Read sensor configuration from the command line."""

    parser = argparse.ArgumentParser(description="Simulate a DDS patient sensor")
    parser.add_argument("--sensor-id", required=True, help="Unique sensor identifier")
    parser.add_argument("--patient-id", required=True, help="Patient monitored by this sensor")
    parser.add_argument(
        "--interval",
        type=float,
        default=2.0,
        help="Seconds between readings (default: 2)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_arguments()
    publish_readings(arguments.sensor_id, arguments.patient_id, arguments.interval)

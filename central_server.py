"""
COE 427 - Distributed Computing
Mini Project 2: Real-Time Patient Monitoring using DDS

Contributor:
    Najud H. AlMahfoz

The central server subscribes to sensor readings, stores them in a CSV file,
reports abnormal readings, and republishes the samples for healthcare
providers. DDS discovery allows sensors and providers to join or leave while
the server is running.

Example:
    python3 central_server.py
"""

from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

import rti.connextdds as dds


# Import the type generated from patient_vitals.idl.
GENERATED_DIRECTORY = Path(__file__).resolve().parent / "generated"
sys.path.insert(0, str(GENERATED_DIRECTORY))

import patient_vitals  # noqa: E402


DOMAIN_ID = 0
SENSOR_TOPIC_NAME = "PatientVitalSigns"
PROVIDER_TOPIC_NAME = "PatientVitalsForProviders"
CSV_FILE = Path(__file__).resolve().parent / "patient_vitals.csv"


def is_abnormal(sample) -> bool:
    """Return True when at least one vital sign is outside safe limits."""

    return (
        sample.heart_rate_bpm < 50
        or sample.heart_rate_bpm > 120
        or sample.systolic_pressure_mmhg > 140
        or sample.oxygen_saturation_percent < 92
    )


def abnormal_reasons(sample) -> list[str]:
    """Return human-readable explanations for abnormal values."""

    reasons = []
    if sample.heart_rate_bpm < 50:
        reasons.append("low heart rate")
    elif sample.heart_rate_bpm > 120:
        reasons.append("high heart rate")
    if sample.systolic_pressure_mmhg > 140:
        reasons.append("high systolic pressure")
    if sample.oxygen_saturation_percent < 92:
        reasons.append("low oxygen saturation")
    return reasons


def ensure_csv_header() -> None:
    """Create the storage file and header if it does not exist."""

    if not CSV_FILE.exists() or CSV_FILE.stat().st_size == 0:
        with CSV_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(
                [
                    "timestamp_ms",
                    "patient_id",
                    "sensor_id",
                    "heart_rate_bpm",
                    "systolic_pressure_mmhg",
                    "diastolic_pressure_mmhg",
                    "oxygen_saturation_percent",
                    "status",
                ]
            )


def store_sample(sample) -> None:
    """Append one received sample to the server's CSV storage file."""

    status = "ABNORMAL" if is_abnormal(sample) else "NORMAL"
    with CSV_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                sample.timestamp_ms,
                sample.patient_id,
                sample.sensor_id,
                f"{sample.heart_rate_bpm:.2f}",
                sample.systolic_pressure_mmhg,
                sample.diastolic_pressure_mmhg,
                f"{sample.oxygen_saturation_percent:.2f}",
                status,
            ]
        )


def run_server() -> None:
    """Create DDS entities and process sensor samples continuously."""

    ensure_csv_header()

    participant_qos = dds.DomainParticipantQos()
    participant_qos.transport_builtin.mask = dds.TransportBuiltinMask.UDPv4

    participant = dds.DomainParticipant(DOMAIN_ID, participant_qos)
    
    sensor_topic = dds.Topic(
        participant,
        SENSOR_TOPIC_NAME,
        patient_vitals.PatientMonitoring.PatientVitalSigns,
    )
    provider_topic = dds.Topic(
        participant,
        PROVIDER_TOPIC_NAME,
        patient_vitals.PatientMonitoring.PatientVitalSigns,
    )

    subscriber = dds.Subscriber(participant)
    reader_qos = dds.DataReaderQos()
    reader_qos.reliability.kind = dds.ReliabilityKind.RELIABLE
    reader_qos.history.kind = dds.HistoryKind.KEEP_LAST
    reader_qos.history.depth = 10
    reader_qos.resource_limits.max_samples = 100

    reader = dds.DataReader(subscriber, sensor_topic, reader_qos)
    publisher = dds.Publisher(participant)
    provider_writer_qos = dds.DataWriterQos()
    provider_writer_qos.reliability.kind = dds.ReliabilityKind.RELIABLE
    provider_writer_qos.history.kind = dds.HistoryKind.KEEP_LAST
    provider_writer_qos.history.depth = 10
    provider_writer_qos.resource_limits.max_samples = 100

    provider_writer = dds.DataWriter(
    publisher, provider_topic, provider_writer_qos
    )

    print("[Central Server] Started successfully.")
    print(f"[Central Server] Receiving from '{SENSOR_TOPIC_NAME}'.")
    print(f"[Central Server] Republishing on '{PROVIDER_TOPIC_NAME}'.")
    print(f"[Central Server] Storage file: {CSV_FILE}")
    print("[Central Server] Waiting for sensors. Press Ctrl+C to stop.\n")

    try:
        while True:
            # take() removes the samples currently available in the reader.
            # Invalid samples are discovery/status notifications, not data.
            for sample, info in reader.take():
                if not info.valid:
                    continue

                store_sample(sample)
                provider_writer.write(sample)

                status = "ABNORMAL" if is_abnormal(sample) else "NORMAL"
                message = (
                    f"Received {sample.patient_id} from {sample.sensor_id}: "
                    f"HR={sample.heart_rate_bpm:.1f}, "
                    f"BP={sample.systolic_pressure_mmhg}/"
                    f"{sample.diastolic_pressure_mmhg}, "
                    f"SpO2={sample.oxygen_saturation_percent:.1f}% - {status}"
                )
                print(f"[Central Server] {message}")

                if status == "ABNORMAL":
                    print(
                        "[ALERT] "
                        + ", ".join(abnormal_reasons(sample))
                        + f" for {sample.patient_id}"
                    )

            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n[Central Server] Leaving the DDS system.")
    finally:
        participant.close()


if __name__ == "__main__":
    run_server()

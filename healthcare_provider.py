"""
COE 427 - Distributed Computing
Mini Project 2: Real-Time Patient Monitoring using DDS

Contributor:
    Najud H. AlMahfoz

This program simulates a healthcare provider. It subscribes to the server's
provider topic and uses a DDS ContentFilteredTopic to receive readings for
one selected patient only.

Example:
    python3 healthcare_provider.py --provider-id Doctor-1 --patient-id Patient-101
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import rti.connextdds as dds


# Import the type generated from patient_vitals.idl.
GENERATED_DIRECTORY = Path(__file__).resolve().parent / "generated"
sys.path.insert(0, str(GENERATED_DIRECTORY))

import patient_vitals  # noqa: E402


DOMAIN_ID = 0
PROVIDER_TOPIC_NAME = "PatientVitalsForProviders"


def is_abnormal(sample) -> bool:
    """Check whether a received reading requires provider attention."""

    return (
        sample.heart_rate_bpm < 50
        or sample.heart_rate_bpm > 120
        or sample.systolic_pressure_mmhg > 140
        or sample.oxygen_saturation_percent < 92
    )


def monitor_patient(provider_id: str, patient_id: str) -> None:
    """Subscribe to one patient and display matching readings."""

    participant_qos = dds.DomainParticipantQos()
    participant_qos.transport_builtin.mask = dds.TransportBuiltinMask.UDPv4

    participant = dds.DomainParticipant(DOMAIN_ID, participant_qos)
    topic = dds.Topic(
        participant,
        PROVIDER_TOPIC_NAME,
        patient_vitals.PatientMonitoring.PatientVitalSigns,
    )

    # The filter is evaluated by DDS, so this provider receives only samples
    # whose patient_id matches the requested patient.
    # RTI Connext requires the SQL expression and parameters to be wrapped in
    # a Filter object before constructing the ContentFilteredTopic.
    content_filter = dds.Filter(
    "patient_id = %0",
    dds.StringSeq([f"'{patient_id}'"])
    )
    filtered_topic = dds.ContentFilteredTopic(
        topic,
        "PatientFilter",
        content_filter,
    )

    subscriber = dds.Subscriber(participant)
    reader_qos = dds.DataReaderQos()
    reader_qos.reliability.kind = dds.ReliabilityKind.RELIABLE
    reader_qos.history.kind = dds.HistoryKind.KEEP_LAST
    reader_qos.history.depth = 10
    reader_qos.resource_limits.max_samples = 100

    reader = dds.DataReader(subscriber, filtered_topic, reader_qos)

    print(f"[{provider_id}] Started monitoring {patient_id}.")
    print(f"[{provider_id}] DDS filter: patient_id = '{patient_id}'")
    print("[Healthcare Provider] Waiting for matching readings. Press Ctrl+C to stop.\n")

    try:
        while True:
            for sample, info in reader.take():
                if not info.valid:
                    continue

                status = "ABNORMAL" if is_abnormal(sample) else "NORMAL"
                print(
                    f"[{provider_id}] {sample.patient_id}: "
                    f"HR={sample.heart_rate_bpm:.1f} bpm, "
                    f"BP={sample.systolic_pressure_mmhg}/"
                    f"{sample.diastolic_pressure_mmhg} mmHg, "
                    f"SpO2={sample.oxygen_saturation_percent:.1f}% "
                    f"-> {status}"
                )

                if status == "ABNORMAL":
                    print(f"[{provider_id} ALERT] Immediate attention required.")

            time.sleep(0.1)
    except KeyboardInterrupt:
        print(f"\n[{provider_id}] Leaving the DDS system.")
    finally:
        participant.close()


def parse_arguments() -> argparse.Namespace:
    """Read provider and patient identifiers from the command line."""

    parser = argparse.ArgumentParser(description="Monitor one patient using DDS")
    parser.add_argument("--provider-id", required=True, help="Healthcare provider identifier")
    parser.add_argument("--patient-id", required=True, help="Patient to monitor")
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_arguments()
    monitor_patient(arguments.provider_id, arguments.patient_id)

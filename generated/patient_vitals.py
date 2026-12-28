
# WARNING: THIS FILE IS AUTO-GENERATED. DO NOT MODIFY.

# This file was generated from patient_vitals.idl
# using RTI Code Generator (rtiddsgen) version 4.7.0.
# The rtiddsgen tool is part of the RTI Connext DDS distribution.
# For more information, type 'rtiddsgen -help' at a command shell
# or consult the Code Generator User's Manual.

from dataclasses import field
from typing import Union, Sequence, Optional
import rti.idl as idl
import rti.rpc as rpc
from enum import IntEnum
import sys
import os
from abc import ABC



PatientMonitoring = idl.get_module("PatientMonitoring")

@idl.struct(
    type_annotations = [idl.type_name("PatientMonitoring::PatientVitalSigns"), ],

    member_annotations = {
        'patient_id': [idl.bound(32),],
        'sensor_id': [idl.bound(32),],
    }
)
class PatientMonitoring_PatientVitalSigns:
    patient_id: str = ""
    sensor_id: str = ""
    timestamp_ms: int = 0
    heart_rate_bpm: idl.float32 = 0.0
    systolic_pressure_mmhg: idl.int16 = 0
    diastolic_pressure_mmhg: idl.int16 = 0
    oxygen_saturation_percent: idl.float32 = 0.0

PatientMonitoring.PatientVitalSigns = PatientMonitoring_PatientVitalSigns

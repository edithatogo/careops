"""Separate private NHWDS summary intake.

SPDX-License-Identifier: Apache-2.0
"""
from ppg_bronze_nhwds_summary import run_cli

if __name__ == "__main__":
    run_cli("nhwds_medical_summary")

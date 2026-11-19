"""Separate NHWDS summary admission.

SPDX-License-Identifier: Apache-2.0
"""
from ppg_bronze_nhwds_flow import run_cli

if __name__ == "__main__":
    run_cli("nhwds_nursing_summary")

"""Dedicated IHACPA table admission.

SPDX-License-Identifier: Apache-2.0
"""
from ppg_bronze_ihacpa_weights_flow import run_cli

if __name__ == "__main__":
    run_cli('ihacpa_nwau_weights_hospital_acquired_complications')

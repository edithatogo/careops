"""Independent IHACPA source price-weight table.

SPDX-License-Identifier: Apache-2.0
"""
from ppg_bronze_ihacpa_weights import run_cli

if __name__ == "__main__":
    run_cli('ihacpa_nwau_weights_hospital_acquired_complications')

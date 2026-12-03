"""Independent complete ABS dataflow source capture.

SPDX-License-Identifier: Apache-2.0
"""
from ppg_bronze_abs import run_cli

if __name__ == "__main__":
    run_cli('abs_census2021_occupation_sa2')

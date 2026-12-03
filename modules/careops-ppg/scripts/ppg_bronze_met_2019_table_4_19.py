"""Separate historical MET source intake.

SPDX-License-Identifier: Apache-2.0
"""
from ppg_bronze_met_workbook import run_cli

if __name__ == "__main__":
    run_cli("met_2019_table_4_19")

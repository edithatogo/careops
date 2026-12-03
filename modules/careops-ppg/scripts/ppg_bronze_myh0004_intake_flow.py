"""Dedicated MYH0004 admission flow. SPDX-License-Identifier: Apache-2.0"""
from ppg_bronze_myhospitals_flow import build_for, write_for


def build(contract, binding):
    return build_for('MYH0004', contract, binding)


if __name__ == '__main__':
    write_for('MYH0004')

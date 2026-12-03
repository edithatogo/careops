"""Require openpyxl's entity-rejecting parser before opening workbook inputs.

SPDX-License-Identifier: Apache-2.0
"""
import os
import sys


def require_safe_openpyxl():
    """Select defusedxml early, or refuse an already-imported unsafe parser."""
    if os.environ.get('OPENPYXL_DEFUSEDXML', 'True') != 'True':
        raise RuntimeError('openpyxl requires defusedxml entity protection')
    if 'openpyxl' not in sys.modules:
        if os.environ.get('OPENPYXL_LXML', 'False') != 'False':
            raise RuntimeError('openpyxl must use the entity-rejecting XML parser')
        os.environ.setdefault('OPENPYXL_LXML', 'False')
    import openpyxl
    if openpyxl.LXML or not openpyxl.DEFUSEDXML:
        raise RuntimeError('openpyxl was already loaded without the required XML protection')
    return openpyxl

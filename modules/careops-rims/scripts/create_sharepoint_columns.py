# Invoke with the explicitly selected repository-local Python3.15.1.
"""Create keyless research governance and funding fields on SharePoint list."""
import json
import os
import subprocess
import sys
import time

LIST_GUID = "{{SHAREPOINT_LIST_ID}}"
WEB_URL = os.environ.get("SHAREPOINT_WEB_URL", "")
if not WEB_URL:
    raise RuntimeError("Set SHAREPOINT_WEB_URL to the approved SharePoint site/web path")

FIELDS_XML = [
    '<Field Type="Note" Name="AuthorORCIDs" DisplayName="Author ORCIDs" NumLines="3" />',
    '<Field Type="Choice" Name="FundingType" DisplayName="Funding Type" Indexed="TRUE"><CHOICES><CHOICE>Commonwealth (NHMRC/MRFF)</CHOICE><CHOICE>State / Qld Health</CHOICE><CHOICE>Philanthropic / Foundation</CHOICE><CHOICE>Commercial / Industry Trial</CHOICE><CHOICE>University Partner</CHOICE><CHOICE>Unfunded / Departmental</CHOICE><CHOICE>Other External Funder</CHOICE></CHOICES></Field>',
    '<Field Type="Choice" Name="IsInternalFunding" DisplayName="Internal Funding"><CHOICES><CHOICE>Yes</CHOICE><CHOICE>No</CHOICE></CHOICES></Field>',
    '<Field Type="Text" Name="ClinicalTrialID" DisplayName="Clinical Trial ID" Indexed="TRUE" />',
    '<Field Type="Choice" Name="IndigenousHealthFocus" DisplayName="Indigenous Health Focus" Indexed="TRUE"><CHOICES><CHOICE>Yes</CHOICE><CHOICE>No</CHOICE></CHOICES></Field>',
    '<Field Type="Choice" Name="StudyDesign" DisplayName="Study Design" Indexed="TRUE"><CHOICES><CHOICE>Randomized Controlled Trial</CHOICE><CHOICE>Systematic Review / Meta-Analysis</CHOICE><CHOICE>Observational / Cohort Study</CHOICE><CHOICE>Clinical Practice Guideline</CHOICE><CHOICE>Case Report</CHOICE><CHOICE>Other Biomedical / Translational</CHOICE></CHOICES></Field>',
    '<Field Type="Text" Name="FieldOfResearch" DisplayName="Field of Research" />',
    '<Field Type="Text" Name="EuropePMC_OpenAccess" DisplayName="Europe PMC Open Access" />',
    '<Field Type="URL" Name="EuropePMC_FullTextURL" DisplayName="Europe PMC Full Text URL" />',
    '<Field Type="Number" Name="EuropePMC_CitedByCount" DisplayName="Europe PMC Citations" />',
]


def create_field(xml: str) -> dict:
    raise RuntimeError('Legacy external-browser execution is retired; use the qualified workload route after exact-target review')


def main():
    raise RuntimeError('Legacy external-browser execution is retired; use the qualified workload route after exact-target review')


if __name__ == "__main__":
    main()

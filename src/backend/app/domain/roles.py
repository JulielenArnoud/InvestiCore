from enum import Enum

class Role(str, Enum):
    CLIENT = "Client"
    BACKOFFICE_ANALYST = "Back-Office Analyst"
    HEAD_OF_INVESTIGATION = "Head of Investigation"
    INVESTIGATOR = "Investigator"
    FORENSIC_EXPERT = "Forensic Expert"

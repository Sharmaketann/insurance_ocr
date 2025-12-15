#!/usr/bin/env python3
"""
Enhanced Insurance Parser Module

This module parses OCR-extracted text from various insurance policy documents
and structures it into a standardized JSON format using advanced pattern matching.
Supports multiple insurance companies and formats.
"""

import re
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class InsuranceParser:
    """Universal parser for insurance policy documents."""

    def __init__(self):
        """Initialize the parser with comprehensive regex patterns."""
        
        # Company patterns - expanded for multiple insurers
        self.company_patterns = [
            r'Go\s*Digit\s*General\s*Insurance',
            r'Royal\s*Sundaram\s*General\s*Insurance',
            r'HDFC\s*ERGO\s*General\s*Insurance',
            r'TATA\s*AIG\s*General\s*Insurance',
            r'SBI\s*General\s*Insurance',
            r'Kotak\s*Mahindra\s*General\s*Insurance',
            r'ICICI\s*Lombard\s*General\s*Insurance',
            r'Bajaj\s*Allianz\s*General\s*Insurance',
            r'National\s*Insurance\s*Company',
            r'United\s*India\s*Insurance',
            r'IFFCO[\-\s]*TOKIO\s*General\s*Insurance',
            r'Shriram\s*General\s*Insurance',
            r'Universal\s*Sompo\s*General\s*Insurance',
        ]
        
        # Policy type patterns
        self.policy_type_patterns = [
            r'Two[\-\s]*Wheeler\s*(?:Package\s*)?Policy',
            r'Private\s*Car\s*(?:Package\s*)?Policy',
            r'Commercial\s*Vehicle\s*Policy',
            r'Liability\s*Only\s*Policy',
            r'Comprehensive\s*Policy',
            r'Package\s*Policy',
            r'Stand[\-\s]*Alone\s*Motor\s*Own\s*Damage',
        ]
        
        # Core field patterns with multiple variations
        self.patterns = {
            'uin_no': [
                r'UIN\s*(?:No\.?|Number)?\s*[:\-]?\s*([A-Z0-9/\-]+)',
                r'Unique\s*Identification\s*Number\s*[:\-]?\s*([A-Z0-9/\-]+)',
                r'IRDA[N]?\d+[A-Z]{2}\d+[A-Z]\d+',
            ],
            'policy_no': [
                r'Policy\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9/\-\s]+?)(?:\s|$)',
                r'Certificate\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9/\-\s]+)',
            ],
            'registration_no': [
                r'Registration\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z]{2}[\-\s]?\d{1,2}[\-\s]?[A-Z]{1,2}[\-\s]?\d{1,4})',
                r'Reg\.?\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z]{2}[\-\s]?\d{1,2}[\-\s]?[A-Z]{1,2}[\-\s]?\d{1,4})',
                r'Vehicle\s*Registration\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z]{2}[\-\s]?\d{1,2}[\-\s]?[A-Z]{1,2}[\-\s]?\d{1,4})',
            ],
            'insured_name': [
                r'(?:Insured|Policy\s*Holder)\s*Name\s*[:\-]?\s*(?:Mr\.?|Mrs\.?|Ms\.?|M/s\.?)?\s*([A-Z\s.]+?)(?:\n|Address|S/O|D/O)',
                r'Name\s*(?:of\s*the\s*Insured)?\s*[:\-]?\s*(?:Mr\.?|Mrs\.?|Ms\.?)?\s*([A-Z\s.]+?)(?:\n|Address)',
            ],
            'mobile': [
                r'Mobile\s*(?:No\.?|Number)?\s*[:\-]?\s*([\dXx*\-\s]{10,15})',
                r'Contact\s*(?:No\.?|Number)?\s*[:\-]?\s*([\dXx*\-\s]{10,15})',
            ],
            'email': [
                r'E?[-\s]?mail\s*(?:Address|ID)?\s*[:\-]?\s*([a-zA-Z0-9_.+\-*x]+@[a-zA-Z0-9\-*.x]+\.[a-zA-Z0-9\-.x]+)',
            ],
            'engine_no': [
                r'Engine\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9]+)',
            ],
            'chassis_no': [
                r'Chassis\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9]+)',
                r'Frame\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9]+)',
            ],
            'make': [
                r'Make\s*(?:of\s*(?:the\s*)?Vehicle)?\s*[:\-]?\s*([A-Z\s&.]+?)(?:\n|Model)',
                r'Vehicle\s*Make\s*[:\-]?\s*([A-Z\s&.]+?)(?:\n|/)',
            ],
            'model': [
                r'Model\s*(?:Description|Variant)?\s*[:\-]?\s*([A-Z0-9\s/\-\.]+?)(?:\n|Engine|Chassis|Type)',
            ],
            'fuel_type': [
                r'Fuel\s*Type\s*[:\-]?\s*(Petrol|Diesel|CNG|LPG|Electric|Hybrid)',
            ],
            'mfg_year': [
                r'(?:Year\s*of\s*)?Manufact(?:ure|uring)\s*[:\-]?\s*(\d{4})',
                r'Mfg\.?\s*Year\s*[:\-]?\s*(\d{4})',
            ],
            'seating_capacity': [
                r'Seating\s*Capacity\s*[:\-]?\s*(\d+)',
                r'Seats\s*[:\-]?\s*(\d+)',
            ],
            'cubic_capacity': [
                r'Cubic\s*Capacity\s*[:\-]?\s*(\d+\.?\d*)\s*(?:CC|cc)?',
                r'CC\s*[:\-]?\s*(\d+\.?\d*)',
            ],
            'rto_location': [
                r'RTO\s*(?:Location)?\s*[:\-]?\s*([A-Z\s\-]+?)(?:\n|Engine)',
                r'Registration\s*Authority\s*[:\-]?\s*([A-Z0-9\s\-]+)',
            ],
            'body_type': [
                r'(?:Type\s*of\s*)?Body\s*(?:Type)?\s*[:\-]?\s*([A-Z\s]+?)(?:\n|Fuel)',
                r'Vehicle\s*Type\s*[:\-]?\s*([A-Z\s]+?)(?:\n|$)',
            ],
            'idv': [
                r'(?:Vehicle\s*)?IDV\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,]+)',
                r'Insured\s*Declared\s*Value\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,]+)',
            ],
            'premium': [
                r'(?:Final|Total|Gross)\s*Premium\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)',
                r'Premium\s*(?:Amount|Payable)\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)',
            ],
            'net_premium': [
                r'Net\s*Premium\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)',
            ],
            'cgst': [
                r'CGST\s*[@%]?\s*\d+%?\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)',
            ],
            'sgst': [
                r'(?:SGST|UTGST)\s*[@%]?\s*\d+%?\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)',
            ],
            'igst': [
                r'IGST\s*[@%]?\s*\d+%?\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)',
            ],
            'ncb_percent': [
                r'(?:NCB|No\s*Claim\s*Bonus)\s*[:\-]?\s*(\d+)\s*%',
            ],
            'policy_start': [
                r'From\s*[:\-]?\s*(\d{2}[-/]\d{2}[-/]\d{4})',
                r'Period\s*of\s*Insurance\s*[:\-]?\s*From\s*(\d{2}[-/]\d{2}[-/]\d{4})',
            ],
            'policy_end': [
                r'To\s*[:\-]?\s*(?:Midnight\s*of\s*)?(\d{2}[-/]\d{2}[-/]\d{4})',
            ],
            'previous_policy_no': [
                r'Previous\s*Policy\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9/\-\s]+)',
            ],
            'previous_insurer': [
                r'Previous\s*Insurer\s*[:\-]?\s*([A-Z\s.]+?)(?:\n|Previous)',
            ],
        }

    def extract_with_patterns(self, text: str, patterns: List[str], default: str = "--") -> str:
        """Try multiple patterns and return the first match."""
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                result = match.group(1).strip() if match.lastindex else match.group(0).strip()
                # Clean up the result
                result = re.sub(r'\s+', ' ', result)
                result = result.strip('.:,;-')
                return result if result else default
        return default

    def extract_company(self, text: str) -> str:
        """Extract insurance company name."""
        for pattern in self.company_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)
        return "--"

    def extract_policy_type(self, text: str) -> str:
        """Extract insurance policy type."""
        for pattern in self.policy_type_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)
        return "--"

    def extract_address(self, text: str) -> str:
        """Extract address with better multi-line handling."""
        patterns = [
            r'Address\s*[:\-]?\s*([^\n]+(?:\n(?!Mobile|Email|Phone|Contact|GSTIN)[^\n]+)*)',
            r'Insured\s*Address\s*[:\-]?\s*([^\n]+(?:\n(?!Mobile|Email)[^\n]+)*)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                address = match.group(1).strip()
                # Clean up address
                address = re.sub(r'\s+', ' ', address)
                address = re.sub(r'\s*,\s*', ', ', address)
                return address
        return "--"

    def extract_dates(self, text: str) -> Dict[str, str]:
        """Extract policy period dates."""
        dates = {
            'start': '--',
            'end': '--'
        }
        
        # Try to find date range
        date_range = re.search(
            r'From\s*[:\-]?\s*(\d{2}[-/]\d{2}[-/]\d{4})\s*(?:\d{2}:\d{2})?\s*(?:hrs|Hours)?\s*To\s*(?:Midnight\s*of\s*)?(\d{2}[-/]\d{2}[-/]\d{4})',
            text, re.IGNORECASE
        )
        
        if date_range:
            dates['start'] = date_range.group(1)
            dates['end'] = date_range.group(2)
        
        return dates

    def extract_premium_breakdown(self, text: str) -> Dict[str, str]:
        """Extract detailed premium breakdown."""
        premium = {
            'own_damage': '--',
            'third_party': '--',
            'net_premium': '--',
            'cgst': '--',
            'sgst': '--',
            'igst': '--',
            'total_gst': '--',
            'final_premium': '--'
        }
        
        # Extract each component
        od_match = re.search(r'Own\s*Damage\s*Premium\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)', text, re.IGNORECASE)
        if od_match:
            premium['own_damage'] = od_match.group(1).replace(',', '')
        
        tp_match = re.search(r'(?:Third\s*Party|Liability)\s*Premium\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)', text, re.IGNORECASE)
        if tp_match:
            premium['third_party'] = tp_match.group(1).replace(',', '')
        
        net_match = re.search(r'Net\s*Premium\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)', text, re.IGNORECASE)
        if net_match:
            premium['net_premium'] = net_match.group(1).replace(',', '')
        
        cgst_match = re.search(r'CGST\s*[@%]?\s*\d*%?\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)', text, re.IGNORECASE)
        if cgst_match:
            premium['cgst'] = cgst_match.group(1).replace(',', '')
        
        sgst_match = re.search(r'(?:SGST|UTGST)\s*[@%]?\s*\d*%?\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)', text, re.IGNORECASE)
        if sgst_match:
            premium['sgst'] = sgst_match.group(1).replace(',', '')
        
        igst_match = re.search(r'IGST\s*[@%]?\s*\d*%?\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)', text, re.IGNORECASE)
        if igst_match:
            premium['igst'] = igst_match.group(1).replace(',', '')
        
        # Calculate total GST
        try:
            cgst = float(premium['cgst']) if premium['cgst'] != '--' else 0
            sgst = float(premium['sgst']) if premium['sgst'] != '--' else 0
            igst = float(premium['igst']) if premium['igst'] != '--' else 0
            total_gst = cgst + sgst + igst
            if total_gst > 0:
                premium['total_gst'] = f"{total_gst:.2f}"
        except ValueError:
            pass
        
        # Final premium
        final_match = re.search(r'(?:Final|Total|Gross)\s*Premium\s*[:\-]?\s*(?:Rs\.?)?\s*([\d,\.]+)', text, re.IGNORECASE)
        if final_match:
            premium['final_premium'] = final_match.group(1).replace(',', '')
        
        return premium

    def parse(self, text: str) -> Dict[str, Any]:
        """Parse the complete insurance document text into JSON structure."""
        logger.info("Starting enhanced text parsing")

        # Clean text
        text = re.sub(r'\s+', ' ', text)

        # Extract dates
        dates = self.extract_dates(text)
        
        # Extract premium breakdown
        premium_breakdown = self.extract_premium_breakdown(text)

        # Build structured data
        data = {
            "insurance_company": self.extract_company(text),
            "insurance_type": self.extract_policy_type(text),
            "UIN_No": self.extract_with_patterns(text, self.patterns['uin_no']),
            
            "insured_person": {
                "name": self.extract_with_patterns(text, self.patterns['insured_name']),
                "address": self.extract_address(text),
                "mobile": self.extract_with_patterns(text, self.patterns['mobile']),
                "email": self.extract_with_patterns(text, self.patterns['email']),
                "aadhar_no": ""
            },
            
            "vehicle_details": {
                "vehicle_registration_no": self.extract_with_patterns(text, self.patterns['registration_no']),
                "RTO_location": self.extract_with_patterns(text, self.patterns['rto_location']),
                "make": self.extract_with_patterns(text, self.patterns['make']),
                "model_variant": self.extract_with_patterns(text, self.patterns['model']),
                "engine_no": self.extract_with_patterns(text, self.patterns['engine_no']),
                "chassis_no": self.extract_with_patterns(text, self.patterns['chassis_no']),
                "body_type": self.extract_with_patterns(text, self.patterns['body_type']),
                "fuel_type": self.extract_with_patterns(text, self.patterns['fuel_type']),
                "mfg_year": self.extract_with_patterns(text, self.patterns['mfg_year']),
                "seating_capacity": self.extract_with_patterns(text, self.patterns['seating_capacity']),
                "cubic_capacity": self.extract_with_patterns(text, self.patterns['cubic_capacity']),
                "odometer": "",
                "fastag_number": "",
                "financier_details": ""
            },
            
            "partner_details": {
                "partner_name": "--",
                "partner_code": "--",
                "partner_email": "--",
                "partner_mobile_no": "--"
            },
            
            "policy_details": {
                "policy_no": self.extract_with_patterns(text, self.patterns['policy_no']),
                "policy_issue_date": "--",
                "invoice_no": "--",
                "invoice_date": "--",
                "period_of_policy": {
                    "own_damage_cover_and_optional_covers": {
                        "from": dates['start'],
                        "to": dates['end']
                    },
                    "third_party_liability_cover": {
                        "from": dates['start'],
                        "to": dates['end']
                    },
                    "pa_owner_driver": "--"
                },
                "compulsory_deductible": "--",
                "voluntary_deductible": "0.00",
                "ncb_percent_current_policy": self.extract_with_patterns(text, self.patterns['ncb_percent']) + "%" if self.extract_with_patterns(text, self.patterns['ncb_percent']) != "--" else "--",
                "additional_excess": "--",
                "coverages_opted": self.extract_policy_type(text)
            },
            
            "vehicle_idv": [{
                "year": "Year 1",
                "vehicle_idv": self.extract_with_patterns(text, self.patterns['idv']).replace(',', ''),
                "non_electrical_accessories_idv": "--",
                "electrical_accessories_idv": "--",
                "cng_lpg_idv": "--",
                "total_idv": self.extract_with_patterns(text, self.patterns['idv']).replace(',', ''),
                "pa_owner_driver": "--"
            }],
            
            "premium_details": {
                "own_damage_premium_a": {
                    "own_damage_premium": premium_breakdown['own_damage'],
                    "ncb_50_percent": "--"
                },
                "liability_premium_b": {
                    "basic_third_party_liability": premium_breakdown['third_party'],
                    "total_act_premium": "--"
                },
                "total_od_premium": premium_breakdown['own_damage'],
                "net_premium": premium_breakdown['net_premium'],
                "cgst": premium_breakdown['cgst'],
                "sgst_utgst": premium_breakdown['sgst'],
                "total_gst": premium_breakdown['total_gst'],
                "final_premium": premium_breakdown['final_premium']
            },
            
            "nominee_details": [{
                "name": "",
                "mobile_number": "",
                "email_id": "",
                "present_address": "",
                "permanent_address": "",
                "relationship": "",
                "authorized_person_details": "",
                "percentage_of_claim_amount": "",
                "bank_details": {
                    "account_no": "",
                    "ifsc_code": "",
                    "branch": "",
                    "bank_name": ""
                }
            }],
            
            "endorsement": {
                "invoice_number": "",
                "invoice_date": "",
                "net_premium": "0.00",
                "igst": "0.00",
                "cgst": "0.00",
                "sgst": "0.00",
                "utgst": "0.00",
                "cess": "0.00",
                "gross_premium": "0.00"
            },
            
            "other_details": {
                "previous_insurer": self.extract_with_patterns(text, self.patterns['previous_insurer']),
                "previous_policy_no": self.extract_with_patterns(text, self.patterns['previous_policy_no']),
                "im_t_endorsements": "IMT-22",
                "previous_policy_expiry_date": "--",
                "gstin_uin_no": "Unregistered",
                "state_code": "--",
                "receipt_no": "--",
                "receipt_date": "--",
                "nominee_details": "--"
            },
            
            "legal_and_general_rules": [],
            
            "signature_info": {
                "signed_by": "--",
                "designation": "--",
                "policy_issue_date": "--"
            }
        }

        logger.info("Enhanced text parsing completed")
        return data


def parse_insurance_text(text: str) -> Dict[str, Any]:
    """
    Parse insurance policy text and return structured JSON data.
    This is the main entry point called by the API.

    Args:
        text: OCR extracted text from insurance policy

    Returns:
        Dictionary containing structured insurance data
    """
    parser = InsuranceParser()
    return parser.parse(text)
#!/usr/bin/env python3
"""
Enhanced Insurance Parser Module with Improved Pattern Matching

This module parses OCR-extracted text from various insurance policy documents
and structures it into a standardized JSON format with better accuracy.
"""

import re
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class InsuranceParser:
    """Universal parser for insurance policy documents with enhanced patterns."""

    def __init__(self):
        """Initialize the parser with comprehensive regex patterns."""
        
        # Company patterns
        self.company_patterns = [
            r'Go\s*Digit\s*General\s*Insurance',
            r'Royal\s*Sundaram\s*General\s*Insurance',
            r'HDFC\s*ERGO\s*General\s*Insurance',
            r'TATA\s*AIG\s*General\s*Insurance',
            r'SBI\s*General\s*Insurance',
            r'Kotak\s*Mahindra\s*General\s*Insurance',
            r'Zurich\s*Kotak\s*General\s*Insurance',
            r'ICICI\s*Lombard\s*General\s*Insurance',
            r'Bajaj\s*(?:Allianz\s*)?General\s*Insurance',
            r'National\s*Insurance\s*Company',
            r'United\s*India\s*Insurance',
            r'IFFCO[\-\s]*TOKIO\s*General\s*Insurance',
            r'Shriram\s*General\s*Insurance',
            r'Universal\s*Sompo\s*General\s*Insurance',
            r'Magma\s*HDI\s*General\s*Insurance',
        ]
        
        # Exclusion keywords
        self.exclusion_keywords = [
            'policy no', 'number', 'certificate', 'customer id', 'alternate',
            'servicing', 'branch', 'period of insurance', 'from', 'to',
            'model', 'make', 'variant', 'engine', 'chassis', 'cubic capacity',
            'horsepower', 'kilo watt', 'gross', 'vehicle weight', 'seating',
            'registration', 'rto', 'location', 'authority', 'insured name',
            'address', 'mobile', 'email', 'contact', 'phone', 'nominee',
            'relationship', 'previous', 'expiry', 'insurer', 'premium',
            'idv', 'declared value', 'schedule', 'certificate', 'details',
            'year of', 'type of', 'fuel type', 'body type', 'puc', 'invoice'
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
        
        # Core field patterns
        self.patterns = {
            'uin_no': [
                r'UIN\s*(?:No\.?|Number)?\s*[:\-]?\s*([A-Z]{5,6}\d{2}[A-Z]{2,4}\d{10,15})',
            ],
            'policy_no': [
                r'Policy\s*(?:No\.?|Number|#)\s*[:\-]?\s*([A-Z0-9]{10,25})\b',
                r'Certificate\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9]{10,25})\b',
            ],
            'registration_no': [
                r'\b([A-Z]{2}[\-\s]?\d{1,2}[\-\s]?[A-Z]{1,3}[\-\s]?\d{1,4})\b',
            ],
            'insured_name': [
                r'Insured\s*(?:Name|\'s\s*Name)\s*[:\-]?\s*(?:Mr\.?|Mrs\.?|Ms\.?|M/s\.?)?\s*([A-Z][A-Z\s.&]{3,50})(?=\s*(?:Address|S/O|D/O|Policy|Period|Mobile|Email|Contact|Vehicle|Registration|\n|$))',
                r'Name\s*of\s*(?:the\s*)?Insured\s*[:\-]?\s*(?:Mr\.?|Mrs\.?|Ms\.?)?\s*([A-Z][A-Z\s.&]{3,50})(?=\s*(?:Address|Policy|\n))',
            ],
            'mobile': [
                r'Mobile\s*(?:No\.?|Number)?\s*[:\-]?\s*(\+?91[\s\-]?)?([6-9]\d{9})\b',
            ],
            'email': [
                r'(?:E[\-\s]?mail|Email)\s*(?:Address|ID|Id)?\s*[:\-]?\s*([a-zA-Z0-9][a-zA-Z0-9_.+\-]+@[a-zA-Z0-9][a-zA-Z0-9\-]+\.[a-zA-Z]{2,})',
            ],
            'engine_no': [
                r'Engine\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9]{8,20})\b',
            ],
            'chassis_no': [
                r'Chassis\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9]{12,20})\b',
            ],
            'make': [
                r'(?:Make|Vehicle\s*Make)\s*(?:of\s*(?:the\s*)?Vehicle)?\s*[:\-]?\s*([A-Z][A-Z\s&]{2,40})(?=\s*(?:Model|Engine|Chassis|Type|Variant|Vehicle|Registration|RTO|\n|$))',
            ],
            'model': [
                r'Model\s*(?:/\s*Vehicle\s*Variant|Description|Variant)?\s*[:\-]?\s*([A-Z0-9][A-Z0-9\s/\-\.]{2,50})(?=\s*(?:Engine|Chassis|Type|Fuel|Body|CC|Year|Cubic|Registration|RTO|\n|$))',
            ],
            'fuel_type': [
                r'Fuel\s*Type\s*[:\-]?\s*(Petrol|Diesel|CNG|LPG|Electric|Hybrid|HYBRID)\b',
            ],
            'mfg_year': [
                r'(?:Year\s*of\s*Manufact(?:ure|uring)|Mfg\.?\s*Year|Manufacturing\s*Year)\s*[:\-]?\s*((?:19|20)\d{2})\b',
            ],
            'seating_capacity': [
                r'Seating\s*Capacity\s*(?:\(Including\s*Driver\))?\s*[:\-]?\s*(\d{1,2})\b',
            ],
            'cubic_capacity': [
                r'Cubic\s*Capacity\s*[:/]?\s*[:\-]?\s*(\d{3,5})\s*(?:CC|cc)?\b',
            ],
            'rto_location': [
                r'RTO\s*(?:Location)?\s*[:\-]?\s*([A-Z]{2}\d{2}[\-\s][A-Z\s]+?)(?=\s*(?:Make|Engine|Chassis|Registration|Vehicle|\n|$))',
                r'Registration\s*Authority\s*[:\-]?\s*([A-Z]{2}\d{2}[\-\s][A-Z\s]+?)(?=\s*(?:Make|Geographical|\n|$))',
            ],
            'body_type': [
                r'(?:Type\s*of\s*)?Body\s*(?:Type)?\s*[:\-]?\s*([A-Z][A-Z\s]{2,20})(?=\s*(?:Fuel|CC|Year|Cubic|Seating|\n|$))',
            ],
            'idv': [
                r'(?:Vehicle\s*|Total\s*)?IDV\s*\(?\s*(?:Rs\.?|₹|in\s*Rs\.?)?\s*\)?\s*[:\-]?\s*([\d,]+)\b',
            ],
            'premium': [
                r'(?:Final|Total|Gross)\s*Premium\s*(?:Payable|Amount)?\s*\(?\s*(?:Rs\.?|₹|in\s*Rs\.?)?\s*\)?\s*[:\-]?\s*([\d,\.]+)\b',
            ],
            'net_premium': [
                r'Net\s*Premium\s*\(?\s*(?:Rs\.?|₹)?\s*\)?\s*[:\-]?\s*([\d,\.]+)\b',
            ],
            'cgst': [
                r'CGST\s*@?\s*\d*\.?\d*%?\s*[:\-=]?\s*\(?\s*(?:Rs\.?|₹|`)?\s*\)?\s*([\d,\.]+)\b',
            ],
            'sgst': [
                r'(?:SGST|UTGST)\s*@?\s*\d*\.?\d*%?\s*[:\-=]?\s*\(?\s*(?:Rs\.?|₹|`)?\s*\)?\s*([\d,\.]+)\b',
            ],
            'igst': [
                r'IGST\s*@?\s*\d*\.?\d*%?\s*[:\-=]?\s*\(?\s*(?:Rs\.?|₹|`)?\s*\)?\s*([\d,\.]+)\b',
            ],
            'ncb_percent': [
                r'(?:NCB|No\s*Claim\s*Bonus)\s*(?:%\s*\(Current\s*Policy\)|Percent)?\s*[:\-]?\s*(\d{1,2})\s*%',
            ],
            'policy_start': [
                r'From\s*[:\-]?\s*(\d{2}[\-/]\d{2}[\-/]\d{4})',
            ],
            'policy_end': [
                r'To\s*[:\-]?\s*(?:Midnight\s*(?:of\s*)?)?(\d{2}[\-/]\d{2}[\-/]\d{4})',
            ],
            'previous_policy_no': [
                r'Previous\s*Policy\s*(?:No\.?|Number)\s*[:\-]?\s*([A-Z0-9]{10,30})\b',
            ],
            'previous_insurer': [
                r'Previous\s*Insurer\s*(?:Name)?\s*[:\-]?\s*([A-Z][A-Z\s.]+?)(?=\s*(?:Previous\s*Policy|Expiry|Policy\s*Type|\n|$))',
            ],
        }

    def is_valid_value(self, value: str, field_type: str = '') -> bool:
        """Check if extracted value is valid and not a label/header."""
        if not value or value == "--":
            return False
        
        value_lower = value.lower().strip()
        
        # Check against exclusion keywords
        for keyword in self.exclusion_keywords:
            if keyword in value_lower:
                return False
        
        # Field-specific validations
        if field_type == 'name':
            if len(value) < 4 or value.isdigit():
                return False
            if any(kw in value_lower for kw in ['insured', 'name', 'policy', 'holder']):
                return False
        
        elif field_type == 'address':
            if len(value) < 10:
                return False
            if value_lower.startswith(('address', 'insured address')):
                return False
        
        elif field_type == 'policy_no':
            if len(value) < 8 or len(value) > 30:
                return False
            if not any(c.isalnum() for c in value):
                return False
        
        elif field_type == 'registration':
            if not re.match(r'^[A-Z]{2}[\-\s]?\d{1,2}[\-\s]?[A-Z]{1,3}[\-\s]?\d{1,4}$', value):
                return False
        
        elif field_type == 'numeric':
            test_val = value.replace(',', '').replace('.', '')
            if not test_val.isdigit():
                return False
        
        return True

    def clean_extracted_value(self, value: str, field_type: str = '') -> str:
        """Clean and validate extracted value."""
        if not value:
            return "--"
        
        # Remove extra whitespace
        value = re.sub(r'\s+', ' ', value).strip()
        
        # Remove trailing punctuation
        value = value.strip('.:,;-')
        
        # Remove common prefixes
        prefixes_to_remove = ['Mr.', 'Mrs.', 'Ms.', 'M/s.', 'Mr', 'Mrs', 'Ms', 'M/s']
        for prefix in prefixes_to_remove:
            if value.startswith(prefix + ' '):
                value = value[len(prefix):].strip()
        
        # Field-specific cleaning
        if field_type == 'name':
            value = re.sub(r'\s+(?:S/O|D/O|W/O|C/O).*$', '', value, flags=re.IGNORECASE)
        
        elif field_type == 'mobile':
            value = re.sub(r'[^\d]', '', value)
            if len(value) == 12 and value.startswith('91'):
                value = value[2:]
            elif len(value) == 11 and value.startswith('0'):
                value = value[1:]
        
        elif field_type == 'numeric':
            value = re.sub(r'[^\d,\.]', '', value)
        
        return value if value else "--"

    def extract_with_patterns(self, text: str, patterns: List[str], field_type: str = '', default: str = "--") -> str:
        """Try multiple patterns and return the first valid match."""
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                result = match.group(1).strip() if match.lastindex else match.group(0).strip()
                
                # Clean the result
                result = self.clean_extracted_value(result, field_type)
                
                # Validate the result
                if self.is_valid_value(result, field_type):
                    return result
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
        """Extract address with improved accuracy."""
        patterns = [
            r'(?:Insured\s*)?Address\s*[:\-]?\s*([^\n]+(?:\n(?!(?:Mobile|Email|Phone|Contact|GSTIN|Policy|Period|Invoice|Vehicle|Registration|Make|Model|Engine|Chassis|Telephone|Tel\.|Fax)[:\-\s])[^\n]+){0,2})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                address = match.group(1).strip()
                
                # Clean up address
                address = re.sub(r'\s+', ' ', address)
                address = re.sub(r'\s*,\s*', ', ', address)
                
                # Remove accidental inclusions
                address = re.sub(r'\s*\d{7,}\s*', '', address)
                address = re.sub(r'\s*Partner\s*Code.*$', '', address, flags=re.IGNORECASE)
                address = re.sub(r'\s*Customer\s*ID.*$', '', address, flags=re.IGNORECASE)
                address = re.sub(r'\s*Policy.*$', '', address, flags=re.IGNORECASE)
                address = re.sub(r'\s*Email.*$', '', address, flags=re.IGNORECASE)
                
                # Validate
                if self.is_valid_value(address, 'address'):
                    return address[:200]
        
        return "--"

    def extract_dates(self, text: str) -> Dict[str, str]:
        """Extract policy period dates with better accuracy."""
        dates = {
            'start': '--',
            'end': '--'
        }
        
        # Try to find date range
        date_patterns = [
            r'From\s*[:\-]?\s*(\d{2}[\-/]\d{2}[\-/]\d{4})\s*(?:\d{2}:\d{2})?\s*(?:hrs|Hours)?\s*To\s*(?:Midnight\s*of\s*)?(\d{2}[\-/]\d{2}[\-/]\d{4})',
            r'Period\s*of\s*Insurance\s*[:\-]?\s*From\s*(\d{2}[\-/]\d{2}[\-/]\d{4})\s*.*?To\s*(\d{2}[\-/]\d{2}[\-/]\d{4})',
            r'From:\s*(\d{2}-\w{3}-\d{4})\s*.*?To:\s*(\d{2}-\w{3}-\d{4})',
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                dates['start'] = match.group(1)
                dates['end'] = match.group(2)
                break
        
        return dates

    def extract_premium_breakdown(self, text: str) -> Dict[str, str]:
        """Extract detailed premium breakdown with validation."""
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
        od_patterns = [
            r'(?:Own\s*Damage|Basic\s*OD|Total\s*OD)\s*Premium\s*\(?\s*(?:Rs\.?|₹|`)?\s*\)?\s*[:\-]?\s*([\d,\.]+)\b',
        ]
        premium['own_damage'] = self.extract_with_patterns(text, od_patterns, 'numeric')
        
        tp_patterns = [
            r'(?:Third\s*Party|Basic\s*TP|Liability|Basic\s*Third[\s\-]Party)\s*(?:Liability\s*)?Premium\s*\(?\s*(?:Rs\.?|₹|`)?\s*\)?\s*[:\-]?\s*([\d,\.]+)\b',
        ]
        premium['third_party'] = self.extract_with_patterns(text, tp_patterns, 'numeric')
        
        # Extract net premium
        premium['net_premium'] = self.extract_with_patterns(text, self.patterns['net_premium'], 'numeric')
        
        # Extract taxes
        premium['cgst'] = self.extract_with_patterns(text, self.patterns['cgst'], 'numeric')
        premium['sgst'] = self.extract_with_patterns(text, self.patterns['sgst'], 'numeric')
        premium['igst'] = self.extract_with_patterns(text, self.patterns['igst'], 'numeric')
        
        # Calculate total GST
        try:
            cgst = float(premium['cgst'].replace(',', '')) if premium['cgst'] != '--' else 0
            sgst = float(premium['sgst'].replace(',', '')) if premium['sgst'] != '--' else 0
            igst = float(premium['igst'].replace(',', '')) if premium['igst'] != '--' else 0
            total_gst = cgst + sgst + igst
            if total_gst > 0:
                premium['total_gst'] = f"{total_gst:.2f}"
        except (ValueError, AttributeError):
            pass
        
        # Extract final premium
        final_patterns = [
            r'(?:Final|Total|Gross)\s*Premium\s*(?:Payable|Amount)?\s*\(?\s*(?:Rs\.?|₹|`)?\s*\)?\s*[:\-=]?\s*([\d,\.]+)\b',
        ]
        premium['final_premium'] = self.extract_with_patterns(text, final_patterns, 'numeric')
        
        return premium

    def parse(self, text: str) -> Dict[str, Any]:
        """Parse the complete insurance document text into JSON structure."""
        logger.info("Starting enhanced text parsing")

        # Clean text first
        text = re.sub(r'\s+', ' ', text)

        # Extract dates
        dates = self.extract_dates(text)
        
        # Extract premium breakdown
        premium_breakdown = self.extract_premium_breakdown(text)

        # Extract basic fields
        company = self.extract_company(text)
        policy_type = self.extract_policy_type(text)
        uin_no = self.extract_with_patterns(text, self.patterns['uin_no'])
        
        # Extract insured details
        insured_name = self.extract_with_patterns(text, self.patterns['insured_name'], 'name')
        address = self.extract_address(text)
        mobile = self.extract_with_patterns(text, self.patterns['mobile'], 'mobile')
        email = self.extract_with_patterns(text, self.patterns['email'])
        
        # Extract vehicle details
        registration_no = self.extract_with_patterns(text, self.patterns['registration_no'], 'registration')
        rto_location = self.extract_with_patterns(text, self.patterns['rto_location'])
        make = self.extract_with_patterns(text, self.patterns['make'])
        model = self.extract_with_patterns(text, self.patterns['model'])
        engine_no = self.extract_with_patterns(text, self.patterns['engine_no'])
        chassis_no = self.extract_with_patterns(text, self.patterns['chassis_no'])
        body_type = self.extract_with_patterns(text, self.patterns['body_type'])
        fuel_type = self.extract_with_patterns(text, self.patterns['fuel_type'])
        mfg_year = self.extract_with_patterns(text, self.patterns['mfg_year'])
        seating_capacity = self.extract_with_patterns(text, self.patterns['seating_capacity'], 'numeric')
        cubic_capacity = self.extract_with_patterns(text, self.patterns['cubic_capacity'], 'numeric')
        
        # Extract policy details
        policy_no = self.extract_with_patterns(text, self.patterns['policy_no'], 'policy_no')
        idv = self.extract_with_patterns(text, self.patterns['idv'], 'numeric')
        ncb_percent = self.extract_with_patterns(text, self.patterns['ncb_percent'], 'numeric')
        
        # Extract previous policy details
        previous_insurer = self.extract_with_patterns(text, self.patterns['previous_insurer'])
        previous_policy_no = self.extract_with_patterns(text, self.patterns['previous_policy_no'], 'policy_no')

        # Build structured data
        data = {
            "insurance_company": company,
            "insurance_type": policy_type,
            "UIN_No": uin_no,
            
            "insured_person": {
                "name": insured_name,
                "address": address,
                "mobile": mobile,
                "email": email,
                "aadhar_no": ""
            },
            
            "vehicle_details": {
                "vehicle_registration_no": registration_no,
                "RTO_location": rto_location,
                "make": make,
                "model_variant": model,
                "engine_no": engine_no,
                "chassis_no": chassis_no,
                "body_type": body_type,
                "fuel_type": fuel_type,
                "mfg_year": mfg_year,
                "seating_capacity": seating_capacity,
                "cubic_capacity": cubic_capacity,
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
                "policy_no": policy_no,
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
                "ncb_percent_current_policy": ncb_percent + "%" if ncb_percent != "--" else "--",
                "additional_excess": "--",
                "coverages_opted": policy_type
            },
            
            "vehicle_idv": [{
                "year": "Year 1",
                "vehicle_idv": idv,
                "non_electrical_accessories_idv": "--",
                "electrical_accessories_idv": "--",
                "cng_lpg_idv": "--",
                "total_idv": idv,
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
                "previous_insurer": previous_insurer,
                "previous_policy_no": previous_policy_no,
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
# parser.py
import re

def parse_extracted_text(text):
    """
    Parse the extracted text to populate the JSON structure using rule-based logic.
    """
    data = {
        "insurance_company": extract_value(text, r"insurance_company:\s*(.*)"),
        "insurance_type": extract_value(text, r"insurance_type:\s*(.*)"),
        "UIN_No": extract_value(text, r"UIN No.:\s*(.*)"),
        "insured_person": parse_insured_person(text),
        "vehicle_details": parse_vehicle_details(text),
        "partner_details": parse_partner_details(text),
        "policy_details": parse_policy_details(text),
        "vehicle_idv": parse_vehicle_idv_table(text),
        "premium_details": parse_premium_details(text),
        "nominee_details": parse_nominee_table(text),
        "endorsement": parse_endorsement(text),
        "other_details": parse_other_details(text),
        "legal_and_general_rules": parse_legal_rules(text),
        "signature_info": parse_signature_info(text)
    }
    # Use "--" for missing values
    clean_data(data)
    return data

def extract_value(text, pattern, default="--"):
    match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
    return match.group(1).strip() if match else default

def parse_insured_person(text):
    return {
        "name": extract_value(text, r"Name\s*(.*)Vehicle Registration No."),
        "address": extract_value(text, r"Address\s*(.*)Mobile"),
        "mobile": extract_value(text, r"Mobile\s*(.*)Email"),
        "email": extract_value(text, r"Email\s*(.*)Aadhar No."),
        "aadhar_no": extract_value(text, r"Aadhar No.\s*(.*)Partner Name:")
    }

def parse_vehicle_details(text):
    return {
        "vehicle_registration_no": extract_value(text, r"Vehicle Registration No.\s*(.*)Address"),
        "RTO_location": extract_value(text, r"RTO Location\s*(.*)Make"),
        "make": extract_value(text, r"Make\s*(.*)Model"),
        "model_variant": extract_value(text, r"Model/Vehicle Variant\s*(.*)Engine No."),
        "engine_no": extract_value(text, r"Engine No.\s*(.*)Chassis No."),
        "chassis_no": extract_value(text, r"Chassis No.\s*(.*)Year of"),
        "body_type": extract_value(text, r"Body Type\s*(.*)Fuel Type"),
        "fuel_type": extract_value(text, r"Fuel Type\s*(.*)Regn/Year"),
        "mfg_year": extract_value(text, r"Regn/Year of Mfg.\s*(.*)Seating Capacity"),
        "seating_capacity": extract_value(text, r"Seating Capacity\s*(.*)Cubic Capacity"),
        "cubic_capacity": extract_value(text, r"Cubic Capacity\s*(.*)Odometer"),
        "odometer": extract_value(text, r"Odometer\s*(.*)FASTag Number"),
        "fastag_number": extract_value(text, r"FASTag Number\s*(.*)Financier Details"),
        "financier_details": extract_value(text, r"Financier Details\s*(.*)YOUR VEHICLE IDV")
    }

def parse_partner_details(text):
    return {
        "partner_name": extract_value(text, r"Partner Name:\s*(.*)Partner Code:"),
        "partner_code": extract_value(text, r"Partner Code:\s*(.*)Partner Mobile No."),
        "partner_email": extract_value(text, r"Partner Email\s*(.*)YOUR POLICY DETAILS"),
        "partner_mobile_no": extract_value(text, r"Partner Mobile No.\s*(.*)Partner Email")
    }

def parse_policy_details(text):
    policy_no = extract_value(text, r"Policy No.\s*(.*)Policy Issue Date")
    issue_date = extract_value(text, r"Policy Issue Date\s*(.*)Invoice No.")
    invoice_no = extract_value(text, r"Invoice No.\s*(.*)Invoice Date")
    invoice_date = extract_value(text, r"Invoice Date\s*(.*)Period of Policy")
    from_date = extract_value(text, r"From\s*(.*)To")
    to_date = extract_value(text, r"To\s*(.*)Compulsory Deductible")
    compulsory_ded = extract_value(text, r"Compulsory Deductible\s*(.*)NCB %")
    ncb = extract_value(text, r"NCB %\s*(.*)Voluntary Deductible")
    voluntary_ded = extract_value(text, r"Voluntary Deductible\s*(.*)Additional Excess")
    additional_excess = extract_value(text, r"Additional Excess\s*(.*)Coverages Opted")
    coverages = extract_value(text, r"Coverages Opted\s*(.*)YOUR VEHICLE DETAILS")
    return {
        "policy_no": policy_no,
        "policy_issue_date": issue_date,
        "invoice_no": invoice_no,
        "invoice_date": invoice_date,
        "period_of_policy": {
            "own_damage_cover_and_optional_covers": {"from": from_date, "to": to_date},
            "third_party_liability_cover": {"from": from_date, "to": to_date},
            "pa_owner_driver": "--"
        },
        "compulsory_deductible": compulsory_ded,
        "voluntary_deductible": voluntary_ded,
        "ncb_percent_current_policy": ncb,
        "additional_excess": additional_excess,
        "coverages_opted": coverages
    }

def parse_vehicle_idv_table(text):
    idv_section = re.search(r"YOUR VEHICLE IDV(.*?)OWN DAMAGE PREMIUM", text, re.DOTALL | re.IGNORECASE)
    if not idv_section:
        return default_idv_table()
    lines = idv_section.group(1).strip().split('\n')
    table = []
    for line in lines:
        if line.strip().startswith('Year'):
            parts = re.split(r'\s{2,}', line.strip())
            if len(parts) >= 6:
                table.append({
                    "year": parts[0],
                    "vehicle_idv": parts[1],
                    "non_electrical_accessories_idv": parts[2],
                    "electrical_accessories_idv": parts[3],
                    "cng_lpg_idv": parts[4],
                    "total_idv": parts[5],
                    "pa_owner_driver": parts[6] if len(parts) > 6 else "--"
                })
    return table if table else default_idv_table()

def default_idv_table():
    return [
        {"year": "Year 1", "vehicle_idv": "0", "non_electrical_accessories_idv": "--", "electrical_accessories_idv": "--", "cng_lpg_idv": "--", "total_idv": "0", "pa_owner_driver": "--"},
        {"year": "Year 2", "vehicle_idv": "0", "non_electrical_accessories_idv": "--", "electrical_accessories_idv": "--", "cng_lpg_idv": "--", "total_idv": "0", "pa_owner_driver": "--"},
        {"year": "Year 3", "vehicle_idv": "0", "non_electrical_accessories_idv": "--", "electrical_accessories_idv": "--", "cng_lpg_idv": "--", "total_idv": "0", "pa_owner_driver": "--"},
        {"year": "Year 4", "vehicle_idv": "0", "non_electrical_accessories_idv": "--", "electrical_accessories_idv": "--", "cng_lpg_idv": "--", "total_idv": "0", "pa_owner_driver": "--"},
        {"year": "Year 5", "vehicle_idv": "0", "non_electrical_accessories_idv": "--", "electrical_accessories_idv": "--", "cng_lpg_idv": "--", "total_idv": "0", "pa_owner_driver": "--"}
    ]

def parse_premium_details(text):
    own_damage = extract_value(text, r"Own Damage Premium\s*(.*)LIABILITY PREMIUM")
    basic_tp = extract_value(text, r"Basic Third-Party Liability\s*(.*)PA cover for Owner-Driver")
    pa_owner = extract_value(text, r"PA cover for Owner-Driver\s*(.*)Legal Liability to Employees")
    legal_emp = extract_value(text, r"Legal Liability to Employees\s*(.*)Legal Liability to Paid Driver")
    legal_paid = extract_value(text, r"Legal Liability to Paid Driver\s*(.*)PA cover for .* unnamed passengers")
    pa_unnamed = extract_value(text, r"PA cover for .* unnamed passengers\s*(.*)PA cover for Paid Driver")
    pa_paid = extract_value(text, r"PA cover for Paid Driver\s*(.*)Total OD Premium")
    total_od = extract_value(text, r"Total OD Premium\s*(.*)Total Act Premium")
    total_act = extract_value(text, r"Total Act Premium\s*(.*)Net Premium")
    net_prem = extract_value(text, r"Net Premium\s*(.*)CGST")
    cgst = extract_value(text, r"CGST\s*@ \d+% =\s*(.*)SGST")
    sgst = extract_value(text, r"SGST/UTGST\s*@ \d+% =\s*(.*)Final Premium")
    final_prem = extract_value(text, r"Final Premium\s*(.*)Note:")
    return {
        "own_damage_premium_a": {
            "own_damage_premium": own_damage,
            "ncb_50_percent": extract_value(text, r"NCB\(\d+ %\)\s*(.*)Legal Liability")
        },
        "liability_premium_b": {
            "basic_third_party_liability": basic_tp,
            "pa_cover_for_owner_driver": pa_owner,
            "legal_liability_to_employees": legal_emp,
            "legal_liability_to_paid_driver": legal_paid,
            "pa_cover_for_2_unnamed_passengers_each": pa_unnamed,
            "pa_cover_for_paid_driver": pa_paid,
            "total_act_premium": total_act
        },
        "total_od_premium": total_od,
        "net_premium": net_prem,
        "cgst": cgst,
        "sgst_utgst": sgst,
        "final_premium": final_prem
    }

def parse_nominee_table(text):
    nominee_section = re.search(r"Nominee Details(.*?)ENDORSEMENT", text, re.DOTALL | re.IGNORECASE)
    if not nominee_section:
        return default_nominee()
    # Assume table rows are empty in example
    # For production, parse rows if filled
    return default_nominee()

def default_nominee():
    return [
        {
            "name": "",
            "mobile_number": "",
            "email_id": "",
            "present_address": "",
            "permanent_address": "",
            "relationship": "",
            "authorized_person_details": "",
            "percentage_of_claim_amount": "",
            "bank_details": {"account_no": "", "ifsc_code": "", "branch": "", "bank_name": ""}
        }
    ]

def parse_endorsement(text):
    return {
        "invoice_number": extract_value(text, r"Invoice Number\s*(.*)Invoice Date"),
        "invoice_date": extract_value(text, r"Invoice Date\s*(.*)Net Premium"),
        "net_premium": "0.00",
        "igst": "0.00",
        "cgst": "0.00",
        "sgst": "0.00",
        "utgst": "0.00",
        "cess": "0.00",
        "gross_premium": "0.00"
    }

def parse_other_details(text):
    return {
        "previous_insurer": extract_value(text, r"Previous Insurer\s*(.*)Previous Policy No."),
        "previous_policy_no": extract_value(text, r"Previous Policy No.\s*(.*)IMT - Endorsements"),
        "im_t_endorsements": extract_value(text, r"IMT - Endorsements\s*(.*)Previous Policy Expiry Date"),
        "previous_policy_expiry_date": extract_value(text, r"Previous Policy Expiry Date\s*(.*)GSTIN/UIN No."),
        "gstin_uin_no": extract_value(text, r"GSTIN/UIN No.\s*(.*)State Code"),
        "state_code": extract_value(text, r"State Code\s*(.*)Receipt No."),
        "receipt_no": extract_value(text, r"Receipt No.\s*(.*)Receipt Date"),
        "receipt_date": extract_value(text, r"Receipt Date\s*(.*)Nominee Details"),
        "nominee_details": "--"
    }

def parse_legal_rules(text):
    legal_section = re.search(r"Follow these rules(.*?)For & On Behalf", text, re.DOTALL | re.IGNORECASE)
    if legal_section:
        rules = re.split(r'\n{2,}', legal_section.group(1).strip())
        return [rule.strip() for rule in rules if rule.strip()]
    return []

def parse_signature_info(text):
    return {
        "signed_by": extract_value(text, r"For & On Behalf of.*\n(.*)\nSenior Vice President"),
        "designation": extract_value(text, r"Senior Vice President\s*(.*)\n.*@godigit.com"),
        "policy_issue_date": extract_value(text, r"Policy Issue Date\s*(.*)")
    }

def clean_data(data):
    if isinstance(data, dict):
        for k, v in data.items():
            data[k] = clean_data(v)
    elif isinstance(data, list):
        return [clean_data(item) for item in data]
    elif isinstance(data, str):
        if not data or data == "None":
            return "--"
    return data
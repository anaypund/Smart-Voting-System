import csv
import os

VOTER_LIST_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'voter_list.csv')

REQUIRED_FIELDS = ['name', 'aadhar_number', 'pan_number', 'phone', 'email', 'age', 'address']


def load_voter_list() -> list[dict]:
    """Load all voters from the CSV file."""
    voters = []
    if not os.path.exists(VOTER_LIST_PATH):
        return voters
    with open(VOTER_LIST_PATH, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            voters.append({k.strip(): v.strip() for k, v in row.items()})
    return voters


def find_voter_by_aadhar(aadhar_number: str) -> dict | None:
    """Find a voter by Aadhaar number. Returns None if not found."""
    aadhar_number = aadhar_number.strip()
    for voter in load_voter_list():
        if voter.get('aadhar_number', '').strip() == aadhar_number:
            return voter
    return None


def find_voter_by_pan(pan_number: str) -> dict | None:
    """Find a voter by PAN number (case-insensitive). Returns None if not found."""
    pan_number = pan_number.strip().upper()
    for voter in load_voter_list():
        if voter.get('pan_number', '').strip().upper() == pan_number:
            return voter
    return None


def find_voter(identifier: str) -> dict | None:
    """Find voter by Aadhaar (12 digits) or PAN (10 chars)."""
    identifier = identifier.strip()
    if identifier.isdigit() and len(identifier) == 12:
        return find_voter_by_aadhar(identifier)
    return find_voter_by_pan(identifier)


def get_voter_list_path() -> str:
    return VOTER_LIST_PATH

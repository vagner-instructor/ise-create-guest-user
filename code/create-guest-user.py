"""
Cisco ISE 3.4
Author: Vagner Silva
Credits: Wallace Serafim
"""

import requests
from requests.auth import HTTPBasicAuth
import datetime
import json
import urllib3
import getpass

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Prompt for ISE and Sponsor credentials and Guest details
ISE_IP = input("ISE IP Address: ").strip()
PORT = 9060
BASE_URL = f"https://{ISE_IP}:{PORT}/ers/config"

USER1 = input("ISE ADMIN username: ").strip()
PASSWORD1 = getpass.getpass("ISE ADMIN password: ").strip()

USER2 = input("ISE SPONSOR username: ").strip()
PASSWORD2 = getpass.getpass("ISE SPONSOR password: ").strip()

first_name = input("Guest FIRST_NAME: ").strip()
last_name = input("Guest LAST_NAME: ").strip()
email = input("Guest E_MAIL: ").strip()
guest_password = getpass.getpass("Guest Password: ").strip()

HEADERS_JSON = {
    "Content-Type": "application/json",
    "Accept": "application/json"
}

def get_sponsor_portal_id():
    url = f"{BASE_URL}/sponsorportal"
    response = requests.get(url, auth=HTTPBasicAuth(USER1, PASSWORD1), headers=HEADERS_JSON, verify=False)
    print(f"Get Sponsor Portal API Response Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        try:
            portal_id = data["SearchResult"]["resources"][0]["id"]
            print(f"Found Sponsor Portal ID: {portal_id}")
            return portal_id
        except Exception as e:
            print(f"Could not parse Sponsor Portal ID: {e}")
            return None
    else:
        print(f"Failed to get sponsor portal. Response: {response.text}")
        return None

def check_guest_exists_by_email(email):
    # Search guests by email address
    url = f"{BASE_URL}/guestuser?filter=emailAddress.EQ.{email}"
    response = requests.get(url, auth=HTTPBasicAuth(USER2, PASSWORD2), headers=HEADERS_JSON, verify=False)
    if response.status_code == 200:
        data = response.json()
        if data["SearchResult"]["total"] > 0:
            guest_id = data["SearchResult"]["resources"][0]["id"]
            print(f"Guest user with email '{email}' already exists with ID: {guest_id}")
            return guest_id
    return None

def check_guest_exists_by_username(username):
    url = f"{BASE_URL}/guestuser?filter=userName.EQ.{username}"
    response = requests.get(url, auth=HTTPBasicAuth(USER2, PASSWORD2), headers=HEADERS_JSON, verify=False)
    if response.status_code == 200:
        data = response.json()
        if data["SearchResult"]["total"] > 0:
            guest = data["SearchResult"]["resources"][0]
            guest_id = guest["id"]
            # Fetch full details to get email
            details_url = f"{BASE_URL}/guestuser/{guest_id}"
            details = requests.get(details_url, auth=HTTPBasicAuth(USER2, PASSWORD2), headers=HEADERS_JSON, verify=False)
            if details.status_code == 200:
                guest_info = details.json().get("GuestUser", {}).get("guestInfo", {})
                guest_email = guest_info.get("emailAddress", "")
                print(f"Guest user '{username}' already exists with ID: {guest_id} and email: {guest_email}")
                return guest_id, guest_email
            else:
                print(f"Failed to fetch guest details. Status: {details.status_code}")
                return guest_id, None
    return None, None

def create_guest_user(portal_id, username, first_name, last_name, email, password):
    url = f"{BASE_URL}/guestuser/"

    from_date = datetime.datetime.now().strftime("%m/%d/%Y %H:%M")
    to_date = (datetime.datetime.now() + datetime.timedelta(days=1)).strftime("%m/%d/%Y %H:%M")

    guest_payload = {
        "GuestUser": {
            "portalId": portal_id,
            "guestType": "Daily (default)",
            "reasonForVisit": "ISE",
            "guestInfo": {
                "userName": username,
                "firstName": first_name,
                "lastName": last_name,
                "emailAddress": email,
                "password": password,
                "enabled": True,
                "notificationLanguage": "English"
            },
            "guestAccessInfo": {
                "validDays": 1,
                "fromDate": from_date,
                "toDate": to_date,
                "location": "San Jose"
            },
            "customFields": {}
        }
    }

    response = requests.post(url, auth=HTTPBasicAuth(USER2, PASSWORD2), headers=HEADERS_JSON, json=guest_payload, verify=False)
    print(f"Create Guest Account Status Code: {response.status_code}")
    if response.status_code == 201:
        print("Guest user created successfully.")
        location = response.headers.get("Location")
        if location:
            print(f"Guest user resource URL: {location}")
            details = requests.get(location, auth=HTTPBasicAuth(USER2, PASSWORD2), headers=HEADERS_JSON, verify=False)
            if details.status_code == 200:
                print("Guest details:")
                print(json.dumps(details.json(), indent=2))
            else:
                print(f"Failed to fetch details. Status: {details.status_code}")
        else:
            print("No Location header returned by ISE.")
        return True
    else:
        print(f"Failed to create guest user. Response: {response.text}")
        return False

def generate_username(first_name, last_name, suffix=""):
    # username = first name + first letter of last name + optional suffix (3 random digits)
    base_username = (first_name + (last_name[0] if last_name else "")).lower()
    return base_username + suffix

import random

def main():
    portal_id = get_sponsor_portal_id()
    if not portal_id:
        print("Cannot proceed without sponsor portal ID.")
        return

    # Check if guest exists by email
    existing_guest_id = check_guest_exists_by_email(email)
    if existing_guest_id:
        print(f"Guest with email '{email}' already exists. Skipping creation.")
        return

    # Try to create username and handle duplicates
    suffix = ""
    attempt = 0
    max_attempts = 10
    while attempt < max_attempts:
        username = generate_username(first_name, last_name, suffix)
        existing_id, existing_email = check_guest_exists_by_username(username)
        if existing_id:
            if existing_email and existing_email.lower() == email.lower():
                print(f"Guest with username '{username}' and email '{email}' already exists. Skipping creation.")
                return
            else:
                # Username exists but email different, try with random 3 digits suffix
                suffix = str(random.randint(100, 999))
                print(f"Username '{username}' exists with different email '{existing_email}'. Trying with suffix '{suffix}'.")
                attempt += 1
                continue
        else:
            # Username not taken, create guest user
            success = create_guest_user(portal_id, username, first_name, last_name, email, guest_password)
            if success:
                return
            else:
                # If creation failed due to username conflict, try again with new suffix
                suffix = str(random.randint(100, 999))
                print(f"Creation failed, retrying with username suffix '{suffix}'.")
                attempt += 1

    print("Failed to create guest user after multiple attempts.")

if __name__ == "__main__":
    main()
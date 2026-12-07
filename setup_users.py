"""One-time local setup for three accounts; never put passwords on GitHub."""
import getpass
import json
from auth import USERS_PATH, ROLES, make_password_record

print("RetailPulse local user setup (not stored on GitHub)")
if USERS_PATH.exists():
    print("A users file already exists. This operation replaces it.")
    answer = input("Type REPLACE to continue, or anything else to cancel: ")
    if answer != "REPLACE":
        raise SystemExit("No changes made.")

users = {}
for role in ROLES:
    print(f"\nRole: {role.upper()}")
    while True:
        username = input("Username: ").strip()
        if username and username not in users and username.isascii() and username.replace("_", "").isalnum():
            break
        print("Use a unique username with letters/numbers/underscores.")
    while True:
        password = getpass.getpass("Password (10+ characters): ")
        confirmation = getpass.getpass("Confirm password: ")
        if password != confirmation:
            print("Passwords did not match.")
        else:
            try:
                record = make_password_record(password)
                break
            except ValueError as error:
                print(error)
    users[username] = {"role": role, **record}

USERS_PATH.parent.mkdir(exist_ok=True)
with USERS_PATH.open("w", encoding="utf-8") as file:
    json.dump(users, file, indent=2)
print(f"\nCreated {len(users)} accounts in {USERS_PATH}.")
print("Keep this file private; do NOT commit it to GitHub.")

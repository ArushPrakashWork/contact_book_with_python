"""Menu-driven contact book that keeps its data in a JSON file between runs."""

import json
import os
import re

DATA_FILE = "contacts.json"
FIELDS = ("name", "phone", "email")


# ---------- Storage ----------

def load_contacts(filename=DATA_FILE):
    """Return the saved contacts, or an empty list if the file is missing or broken."""
    if not os.path.exists(filename):
        return []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError, OSError):
        return _start_empty(filename, "could not be read")

    valid = isinstance(data, list) and all(
        isinstance(c, dict) and isinstance(c.get("name"), str) and c["name"].strip()
        for c in data
    )
    if not valid:
        return _start_empty(filename, "has an unexpected format")

    # Keep only the known fields; fill any missing ones with ""
    return [{k: str(c.get(k, "")) for k in FIELDS} for c in data]


def _start_empty(filename, reason):
    """Keep a copy of the unusable file (so nothing is lost) and start with no contacts."""
    print(f"Note: {filename} {reason}. Starting with an empty contact book.")
    try:
        os.replace(filename, filename + ".bak")
        print(f"      The old file was kept as {filename}.bak")
    except OSError:
        pass
    return []


def save_contacts(contacts, filename=DATA_FILE):
    """Write contacts to disk safely (temp file first, then swap it in)."""
    tmp = filename + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(contacts, f, indent=2, ensure_ascii=False)
    os.replace(tmp, filename)


# ---------- Validation ----------

def clean_name(text):
    name = " ".join(text.split())
    if not name:
        raise ValueError("Name cannot be empty.")
    return name


def clean_phone(text):
    phone = text.strip()
    if phone and not re.fullmatch(r"\+?[\d\s\-().]{3,20}", phone):
        raise ValueError("Phone may contain only digits, spaces and + - ( ) .")
    return phone


def clean_email(text):
    email = text.strip()
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Email must look like name@example.com.")
    return email


# ---------- Core operations ----------

def add_contact(contacts, name, phone="", email=""):
    contact = {
        "name": clean_name(name),
        "phone": clean_phone(phone),
        "email": clean_email(email),
    }
    contacts.append(contact)
    return contact


def search_contacts(contacts, query):
    """Return contacts whose name contains the query (case-insensitive)."""
    q = query.strip().lower()
    return [c for c in contacts if q in c["name"].lower()]


def edit_contact(contact, name=None, phone=None, email=None):
    """Update only the fields given (None = keep the current value)."""
    new = {
        "name": clean_name(name) if name is not None else contact["name"],
        "phone": clean_phone(phone) if phone is not None else contact["phone"],
        "email": clean_email(email) if email is not None else contact["email"],
    }
    contact.update(new)  # applied only after every field passed validation
    return contact


def delete_contact(contacts, contact):
    contacts.remove(contact)


# ---------- Menu helpers ----------

def show(contacts_to_show):
    if not contacts_to_show:
        print("  (no contacts)")
        return
    for i, c in enumerate(contacts_to_show, 1):
        details = " | ".join(x for x in (c["phone"], c["email"]) if x)
        print(f"  {i}. {c['name']}" + (f"  -  {details}" if details else ""))


def ask(prompt, cleaner, default=None):
    """Keep asking until the cleaner accepts the input. Blank keeps `default` if one is given."""
    while True:
        text = input(prompt)
        if default is not None and not text.strip():
            return default
        try:
            return cleaner(text)
        except ValueError as err:
            print(f"  Error: {err}")


def pick_contact(contacts):
    """Search by part of a name, then let the user choose one match."""
    query = input("Part of the name: ")
    matches = search_contacts(contacts, query)
    if not matches:
        print("  No matching contacts.")
        return None
    if len(matches) == 1:
        return matches[0]
    show(matches)
    while True:
        choice = input("Choose a number (blank to cancel): ").strip()
        if not choice:
            return None
        if choice.isdigit() and 1 <= int(choice) <= len(matches):
            return matches[int(choice) - 1]
        print("  Please enter one of the listed numbers.")


def menu_add(contacts):
    name = ask("Name: ", clean_name)
    phone = ask("Phone (optional): ", clean_phone)
    email = ask("Email (optional): ", clean_email)
    add_contact(contacts, name, phone, email)
    save_contacts(contacts)
    print(f"  Added {name}.")


def menu_list(contacts):
    print(f"\nAll contacts ({len(contacts)}):")
    show(sorted(contacts, key=lambda c: c["name"].lower()))


def menu_search(contacts):
    query = input("Search for: ")
    matches = search_contacts(contacts, query)
    print(f"\n{len(matches)} match(es):")
    show(matches)


def menu_edit(contacts):
    c = pick_contact(contacts)
    if not c:
        return
    print(f"  Editing {c['name']} (press Enter to keep the current value)")
    name = ask(f"Name [{c['name']}]: ", clean_name, default=c["name"])
    phone = ask(f"Phone [{c['phone']}]: ", clean_phone, default=c["phone"])
    email = ask(f"Email [{c['email']}]: ", clean_email, default=c["email"])
    edit_contact(c, name, phone, email)
    save_contacts(contacts)
    print("  Contact updated.")


def menu_delete(contacts):
    c = pick_contact(contacts)
    if not c:
        return
    if input(f"Delete {c['name']}? (y/n): ").strip().lower() == "y":
        delete_contact(contacts, c)
        save_contacts(contacts)
        print("  Contact deleted.")
    else:
        print("  Cancelled.")


MENU = """
===== Contact Book =====
1. Add contact
2. List contacts
3. Search by name
4. Edit contact
5. Delete contact
6. Quit"""

ACTIONS = {"1": menu_add, "2": menu_list, "3": menu_search, "4": menu_edit, "5": menu_delete}


def main():
    contacts = load_contacts()
    while True:
        print(MENU)
        choice = input("Choose an option (1-6): ").strip()
        if choice == "6":
            print("Goodbye!")
            break
        action = ACTIONS.get(choice)
        if action:
            action(contacts)
        else:
            print("  Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()

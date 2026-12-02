# Contact Book

A menu-driven Python contact management application that allows users to add, view, search, edit, and delete contacts. It stores contact details (name, phone number, and email) in a JSON file, ensuring data is preserved between program runs.

## Features
- Add new contacts with name, phone number, and email.
- Display all saved contacts alphabetically.
- Search contacts using partial names (case-insensitive).
- Edit existing contact details.
- Delete contacts with confirmation.
- Validate names, phone numbers, and email addresses.
- Automatically load and save contacts using JSON.
- Handle missing or corrupted files safely with backup support.

## Technologies Used
- Python
- JSON Module
- OS Module
- RE Module (Regular Expressions)

## How to Run
1. Make sure Python is installed.
2. Download or clone this repository.
3. Open the project folder in your terminal.
4. Run:

   `python contact_book.py`

5. Follow the menu options to manage your contacts.

## Data Storage
Contacts are stored in `contacts.json` and automatically loaded when the program starts. Changes are saved automatically, so your data remains available after restarting the application.

## Purpose
This project was created to practise Python functions, dictionaries, lists, file handling, JSON data storage, input validation, and CRUD operations.

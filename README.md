# Email Automation Project

This project automates sending emails using Python. It can send personalized emails, read recipient lists from Excel files, and schedule emails automatically.

## Features
- Send emails using Gmail or any SMTP server.
- Read recipients and email content from Excel files.
- Store email credentials securely in a `.env` file.
- Schedule emails using Python `schedule` library.

## Installation
1. Make sure Python is installed.
2. Navigate to the project folder in your terminal.
3. Install required packages:
```
pip install -r requirements.txt
```

## Usage
1. Store your email credentials in a `.env` file:
```
EMAIL=your_email@gmail.com
PASSWORD=your_password_or_app_password
```
2. Place your recipient list in an Excel file if needed.
3. Run the main script:
```
python src/main.py
```
**Note:** Never push your `.env` file to public repositories.

## Folder Structure
```
email-automation/
├─ requirements.txt
├─ README.md
├─ .env
├─ src/
│   └─ main.py
├─ dashboard/
│   └─ dashboard.py
```

## Author
Siddharth Chaudhary

# Gmail Extract App

This project was built to solve my specific problem of extracting book order details from Gmail messages and storing them in records.json. It is not a generic template.

## What it does

- Authenticates with the Gmail API using Google OAuth
- Reads message IDs from email_ids.json
- Downloads matching emails
- Uses Beautiful Soup to parse the email HTML and extract book and address data
- Extracts the order date, books, and shipping address
- Saves the parsed data to records.json

## Requirements

- Python 3.9+
- A Google Cloud project with Gmail API enabled
- OAuth client credentials downloaded as credentials.json
- beautifulsoup4 for parsing email HTML

## Setup

- Create and activate a virtual environment.
- Install the required packages with pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib beautifulsoup4.

- Place credentials.json in the project root.
- Run the app with python app.py.

## Output

- token.json is created automatically after the first successful login.
- records.json is overwritten with the extracted book records.

## Important

Do not commit credentials.json or token.json to version control. They contain sensitive authentication data.

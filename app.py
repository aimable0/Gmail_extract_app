import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime

from bs4 import BeautifulSoup
import json
import base64

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

# Returns message ids.
def get_msg_ids(msgObject):
    ids = []
    for msg in msgObject:
        ids.append(msg["id"])
    return ids

def store_msg_ids(ids, filename):
    message_ids = {}
    message_ids["ids"] = ids
    with open(filename, "w") as f:
        json.dump(message_ids, f, indent=2)

def get_ligonier_books():
    return None

# returns a book record dict containing: date, books, address.
def book_record(msg):
    record = {}
    # date
    timestamp_ms = msg["internalDate"]
    date = datetime.fromtimestamp(int(timestamp_ms) / 1000)
    record["date"] = str(date.date())

    # body data
    data = msg["payload"]["body"]["data"]
    html = base64.urlsafe_b64decode(data).decode("utf-8")

    # parse html
    soup = BeautifulSoup(html, 'html.parser')

    # parse books
    books = soup.find_all('li')
    record["books"] = []
    for book in books:
        if 'em' in str(book):
            record["books"] += [book.getText()]

    # The address the books were sent to
    record["address"] = []
    try:
        address = soup.find_all('div')[10]
        address_text = address.getText()
        record["address"] += [address_text]
    except IndexError:
        try:
            fn = soup.find_all("span")
            record["address"] += [fn[3].getText().strip()]
            record["address"] += [fn[5].getText().strip()]
            record["address"] += [fn[6].getText().strip()]
        except IndexError:
            record["address"] += ["Missing"]
    return record

# Writes the data to json file.
def store_data_to_json(records, filename):
    if records:
        with open(filename, "w") as f:
            json.dump(records, f, indent=2)
    else:
        print("Records is empty!")

def main():
  """Shows basic usage of the Gmail API.
  Lists the user's Gmail labels.
  """
  creds = None
  # The file token.json stores the user's access and refresh tokens, and is
  # created automatically when the authorization flow completes for the first
  # time.
  if os.path.exists("token.json"):
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)
  # If there are no (valid) credentials available, let the user log in.
  if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
      creds.refresh(Request())
    else:
      flow = InstalledAppFlow.from_client_secrets_file(
          "credentials.json", SCOPES
      )
      creds = flow.run_local_server(port=0)
    # Save the credentials for the next run
    with open("token.json", "w") as token:
      token.write(creds.to_json())

  try:
    # Terminal
    print("\n========  OUTPUT  =========")

    # books record
    records = []

    # Call the Gmail API
    service = build("gmail", "v1", credentials=creds)

    # get messages from ligonier.org and get ids and store them in json file
    # result = service.users().messages().list(userId="me", q="from:service@ligonier.org", maxResults = 500).execute() # we need to increase the results
    # ids = get_msg_ids(result["messages"])
    # store_msg_ids(ids, "email_ids.json")

    ids_obj = {}
    with open("email_ids.json") as fp:
        ids_obj = json.load(fp)

    ids_list = ids_obj["ids"]
    title = "Thank you for your support."

    ids_list = ids_obj["ids"]
    print("Loading ...")
    for id in ids_list:
        msg = service.users().messages().get(userId="me", id=id).execute()
        if title in msg["snippet"] or "Your order is complete" in msg["snippet"]:
            records.append(book_record(msg))

    print("Storing ...")
    # Store the records to a jsonfile.
    store_data_to_json(records, "records.json")
    print("Records parsed and stored succesfully!")

    print("\n========  END  ==============")
  except HttpError as error:
    # TODO(developer) - Handle errors from gmail API.
    print(f"An error occurred: {error}")

if __name__ == "__main__":
  main()
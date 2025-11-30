import os.path
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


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
      if not os.path.exists("credentials.json"):
          print("ERROR: credentials.json not found. Please download it from Google Cloud Console.")
          return

      flow = InstalledAppFlow.from_client_secrets_file(
          "credentials.json", SCOPES
      )
      creds = flow.run_local_server(port=0)
    # Save the credentials for the next run
    with open("token.json", "w") as token:
      token.write(creds.to_json())

  try:
    # Call the Gmail API
    service = build("gmail", "v1", credentials=creds)
    
    print("Successfully connected to Gmail API.")
    print("Searching for recent newsletters (last 48h)...")

    # Calculate date for 2 days ago
    # q parameter: 'category:updates' is a good proxy for newsletters, or just look for 'unsubscribe'
    # We can refine this query.
    query = 'category:updates after:2d' 
    
    results = service.users().messages().list(userId="me", q=query, maxResults=10).execute()
    messages = results.get("messages", [])

    if not messages:
      print("No messages found.")
      return

    print(f"Found {len(messages)} messages:")
    for message in messages:
      msg = service.users().messages().get(userId="me", id=message["id"]).execute()
      headers = msg["payload"]["headers"]
      subject = next((h["value"] for h in headers if h["name"] == "Subject"), "No Subject")
      snippet = msg.get("snippet", "")
      
      print(f"- [{subject}]")
      print(f"  Snippet: {snippet[:100]}...")
      print("-" * 40)

  except HttpError as error:
    print(f"An error occurred: {error}")


if __name__ == "__main__":
  main()

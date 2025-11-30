from typing import List, Any
import os
import base64
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from src.core.interfaces import Agent
from src.core.types import Newsletter

class CollectorAgent(Agent):
    """
    The Collector Agent.
    Fetches emails from Gmail that match newsletter criteria.
    """
    
    def __init__(self):
        super().__init__(name="Collector")
        self.scopes = ["https://www.googleapis.com/auth/gmail.readonly"]
        self.creds_file = "credentials.json"
        self.token_file = "token.json"

    def process(self, input_data: Any = None, hours: int = 24, max_results: int = 20) -> List[Newsletter]:
        """
        Connects to Gmail and fetches recent newsletters.
        Args:
            input_data: Unused.
            hours: Look back window in hours (default 24).
            max_results: Maximum number of emails to fetch (default 20).
        """
        self.log("Connecting to Gmail...")
        creds = self._get_credentials()
        if not creds:
            self.log("Failed to get credentials.", level="ERROR")
            return []

        service = build("gmail", "v1", credentials=creds)
        
        # Calculate time query
        after_time = int((datetime.now() - timedelta(hours=hours)).timestamp())
        
        # Query: label:Newsletters AND after:TS
        query = f'label:Newsletters after:{after_time}' 
        self.log(f"Searching with query: {query}, Max Results: {max_results}")
        
        try:
            results = service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
            messages = results.get("messages", [])
            
            newsletters = []
            for message in messages:
                msg = service.users().messages().get(userId="me", id=message["id"]).execute()
                newsletter = self._parse_gmail_message(msg)
                if newsletter:
                    newsletters.append(newsletter)
                    
            self.log(f"Fetched {len(newsletters)} newsletters.")
            return newsletters
        except Exception as e:
            self.log(f"Error fetching messages: {e}", level="ERROR")
            return []

    def _get_credentials(self):
        """Retrieves or refreshes Google OAuth credentials."""
        creds = None
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, self.scopes)
        # We assume the token exists from the PoC phase. 
        # If not, we would need the flow logic again, but let's keep it simple for the agent.
        return creds

    def _parse_gmail_message(self, msg: dict) -> Newsletter:
        """Converts a Gmail API message dict into a Newsletter object."""
        try:
            headers = msg["payload"]["headers"]
            subject = next((h["value"] for h in headers if h["name"] == "Subject"), "No Subject")
            sender = next((h["value"] for h in headers if h["name"] == "From"), "Unknown Sender")
            
            # Get body
            body = ""
            if "parts" in msg["payload"]:
                for part in msg["payload"]["parts"]:
                    if part["mimeType"] == "text/plain":
                        data = part["body"].get("data")
                        if data:
                            body += base64.urlsafe_b64decode(data).decode("utf-8")
            else:
                data = msg["payload"]["body"].get("data")
                if data:
                    body = base64.urlsafe_b64decode(data).decode("utf-8")
            
            # Simple fallback if body is empty (e.g. only HTML)
            if not body:
                body = msg.get("snippet", "")

            return Newsletter(
                source=sender,
                subject=subject,
                content=body,
                received_at=datetime.fromtimestamp(int(msg["internalDate"]) / 1000),
                raw_data=msg
            )
        except Exception as e:
            self.log(f"Error parsing message {msg.get('id')}: {e}", level="ERROR")
            return None

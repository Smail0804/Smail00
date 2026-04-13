import requests
from config import GRAPH_ENDPOINT


def create_draft_reply(token: str, email: dict, reply_text: str) -> dict:
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    email_id = email["id"]
    subject = email.get("subject", "")
    sender_email = email.get("from", {}).get("emailAddress", {}).get("address", "")
    sender_name = email.get("from", {}).get("emailAddress", {}).get("name", "")

    # Antwort-Entwurf als HTML formatieren
    html_body = reply_text.replace("\n", "<br>")

    draft_payload = {
        "subject": f"Re: {subject}",
        "body": {
            "contentType": "HTML",
            "content": f"<p>{html_body}</p>",
        },
        "toRecipients": [
            {
                "emailAddress": {
                    "address": sender_email,
                    "name": sender_name,
                }
            }
        ],
    }

    # Entwurf im Drafts-Ordner speichern
    url = f"{GRAPH_ENDPOINT}/me/messages"
    response = requests.post(url, headers=headers, json=draft_payload)
    response.raise_for_status()

    draft = response.json()
    print(f"  Entwurf gespeichert: '{draft['subject']}' (ID: {draft['id'][:20]}...)")
    return draft

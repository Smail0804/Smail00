import anthropic
from config import ANTHROPIC_API_KEY

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def generate_reply(email: dict) -> str:
    sender = email.get("from", {}).get("emailAddress", {}).get("name", "Unbekannt")
    subject = email.get("subject", "(kein Betreff)")
    body = email.get("body", {}).get("content", "")

    # HTML-Tags grob entfernen für bessere Lesbarkeit
    import re
    body_clean = re.sub(r"<[^>]+>", " ", body).strip()
    body_clean = re.sub(r"\s+", " ", body_clean)[:3000]  # Max 3000 Zeichen

    prompt = f"""Du bist ein professioneller E-Mail-Assistent.
Deine Aufgabe ist es, einen höflichen und professionellen Antwort-Entwurf zu erstellen.

Absender: {sender}
Betreff: {subject}

Inhalt der E-Mail:
{body_clean}

Schreibe einen passenden Antwort-Entwurf auf Deutsch.
- Sei höflich und professionell
- Beantworte die gestellten Fragen soweit möglich
- Falls du nicht genug Kontext hast, formuliere eine freundliche Rückfrage
- Schreibe NUR den Entwurf, keine Erklärungen darum herum
- Beginne mit einer passenden Anrede und beende mit einer passenden Grußformel"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text

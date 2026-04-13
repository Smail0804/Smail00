import time
import sys
from datetime import datetime

from config import CHECK_INTERVAL_MINUTES
from mail_reader import get_access_token, get_unread_emails
from reply_generator import generate_reply
from draft_creator import create_draft_reply


def run_once():
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Prüfe neue E-Mails...")

    token = get_access_token()
    emails = get_unread_emails(token)

    if not emails:
        print("  Keine ungelesenen E-Mails gefunden.")
        return

    print(f"  {len(emails)} ungelesene E-Mail(s) gefunden.")

    for email in emails:
        sender = email.get("from", {}).get("emailAddress", {}).get("name", "Unbekannt")
        subject = email.get("subject", "(kein Betreff)")
        print(f"\n  Verarbeite: '{subject}' von {sender}")

        try:
            reply = generate_reply(email)
            create_draft_reply(token, email, reply)
        except Exception as e:
            print(f"  Fehler bei dieser E-Mail: {e}")
            continue

    print(f"\n  Fertig. {len(emails)} Entwurf/Entwürfe in Drafts gespeichert.")


def main():
    print("=" * 50)
    print("  Mail-Agent gestartet")
    print(f"  Intervall: alle {CHECK_INTERVAL_MINUTES} Minuten")
    print("  Modus: Nur Entwürfe (kein automatischer Versand)")
    print("  Beenden: Strg+C")
    print("=" * 50)

    if "--once" in sys.argv:
        run_once()
        return

    while True:
        try:
            run_once()
            print(f"\n  Nächste Prüfung in {CHECK_INTERVAL_MINUTES} Minuten...")
            time.sleep(CHECK_INTERVAL_MINUTES * 60)
        except KeyboardInterrupt:
            print("\n\nAgent beendet.")
            break
        except Exception as e:
            print(f"\nFehler: {e}")
            print("Warte 60 Sekunden und versuche es erneut...")
            time.sleep(60)


if __name__ == "__main__":
    main()

import msal
import requests
from config import MS_CLIENT_ID, MS_AUTHORITY, MS_SCOPES, GRAPH_ENDPOINT, MAX_EMAILS_PER_RUN

TOKEN_CACHE_FILE = "token_cache.json"


def get_access_token():
    cache = msal.SerializableTokenCache()

    # Gespeicherten Token laden (falls vorhanden)
    try:
        with open(TOKEN_CACHE_FILE, "r") as f:
            cache.deserialize(f.read())
    except FileNotFoundError:
        pass

    app = msal.PublicClientApplication(
        client_id=MS_CLIENT_ID,
        authority=MS_AUTHORITY,
        token_cache=cache,
    )

    accounts = app.get_accounts()
    result = None

    if accounts:
        result = app.acquire_token_silent(MS_SCOPES, account=accounts[0])

    if not result:
        # Erster Login: Browser öffnet sich zur Anmeldung
        flow = app.initiate_device_flow(scopes=MS_SCOPES)
        print(f"\n{flow['message']}\n")
        result = app.acquire_token_by_device_flow(flow)

    # Token-Cache speichern
    with open(TOKEN_CACHE_FILE, "w") as f:
        f.write(cache.serialize())

    if "access_token" not in result:
        raise Exception(f"Login fehlgeschlagen: {result.get('error_description')}")

    return result["access_token"]


def get_unread_emails(token: str) -> list[dict]:
    headers = {"Authorization": f"Bearer {token}"}
    url = (
        f"{GRAPH_ENDPOINT}/me/mailFolders/inbox/messages"
        f"?$filter=isRead eq false"
        f"&$top={MAX_EMAILS_PER_RUN}"
        f"&$select=id,subject,from,body,receivedDateTime"
        f"&$orderby=receivedDateTime desc"
    )
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json().get("value", [])

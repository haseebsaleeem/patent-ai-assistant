import base64
import json
import time

import httpx

from app.core.config import settings

_token_cache = {"token": None, "expires_at": 0}


def get_access_token():
    if _token_cache["token"] and time.time() < _token_cache["expires_at"] - 60:
        return _token_cache["token"]

    credentials = f"{settings.epo_ops_consumer_key}:{settings.epo_ops_consumer_secret}"
    encoded = base64.b64encode(credentials.encode()).decode()

    response = httpx.post(
        settings.epo_ops_auth_url,
        headers={
            "Authorization": f"Basic {encoded}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        data={"grant_type": "client_credentials"},
    )
    response.raise_for_status()
    data = response.json()
    _token_cache["token"] = data["access_token"]
    _token_cache["expires_at"] = time.time(
    ) + int(data.get("expires_in", 1200))
    return _token_cache["token"]


def search_patents(query: str, range_start=1, range_end=3):
    token = get_access_token()
    # Requesting biblio + abstract together in one call, to avoid a separate
    # round-trip per patent for the abstract text.
    url = f"{settings.epo_ops_base_url}/published-data/search/biblio,abstract"

    response = httpx.get(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
        },
        params={
            "q": query,
            "Range": f"{range_start}-{range_end}",
        },
        timeout=30,
    )
    print(f"Status code: {response.status_code}")
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    # A deliberately narrow, real query — matches the kind of thing our
    # extract_concepts() step already produces as keywords.
    result = search_patents(
        'ta="water bottle" AND ta=sensor', range_start=1, range_end=3)

    with open("epo_ops_sample_response.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print("Full response saved to epo_ops_sample_response.json")
    print()
    print("First 3000 characters:")
    print(json.dumps(result, indent=2)[:3000])

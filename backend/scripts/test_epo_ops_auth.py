import base64

import httpx

from app.core.config import settings


def get_access_token():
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
    return response.json()


if __name__ == "__main__":
    result = get_access_token()
    print("Success! Token details:")
    print(f"  Token type: {result.get('token_type')}")
    print(f"  Expires in: {result.get('expires_in')} seconds")
    print(
        f"  Access token (first 20 chars): {result.get('access_token', '')[:20]}...")

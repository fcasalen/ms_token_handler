import base64
import hashlib
import re
import secrets
from datetime import datetime, timezone
from urllib.parse import urlencode, urlparse
from uuid import uuid4

from .driver import Request


def is_valid_https_url(url: str) -> bool:
    try:
        result = urlparse(url)
        return result.scheme == "https" and bool(result.netloc)
    except Exception:
        return False


def get_auth_uri(params: dict[str, str], authorize_url: str) -> str:
    """
    Generates the authorization URI for Microsoft login.

    Args:
        params (dict[str, str]): A dictionary containing the query parameters for
            the authorization request.
        authorize_url (str): The base URL for Microsoft login.

    Returns:
        str: The complete authorization URI that can be used to initiate the OAuth2
            flow with Microsoft.
    """
    query = urlencode(params)
    auth_uri = f"{authorize_url}?{query}"
    return auth_uri


def generate_random_uuid() -> str:
    """Generates a random UUID string.

    Returns:
        str: A randomly generated UUID string.
    """
    return str(uuid4())


def now() -> float:
    """Returns the current UTC timestamp.

    Returns:
        float: The current UTC timestamp.
    """
    return datetime.now(timezone.utc).timestamp()


def get_params_with_code_challenge(
    client_id: str, redirect_uri: str, scope: str
) -> tuple[dict[str, str], str]:
    """
    Generates a code challenge and code verifier for PKCE and also generates state
    and nonce values.

    Returns:
        tuple[dict[str, str], str]: A tuple containing the authorization parameters
            dictionary and the code verifier.
    """
    code_verifier = secrets.token_urlsafe(43)

    code_challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode("ascii")).digest())
        .rstrip(b"=")
        .decode("ascii")
    )
    state = secrets.token_urlsafe(16)
    nonce = secrets.token_urlsafe(64)
    params = {
        "client_id": client_id,
        "response_type": "code",
        "redirect_uri": redirect_uri,
        "scope": scope,
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "nonce": nonce,
        "client_info": "1",
    }
    return params, code_verifier


def assess_requests_get_payload(
    requests: list[Request],
    redirect_uri: str,
    client_id: str,
    scope: str,
    code_verifier: str,
) -> dict[str, str]:
    """
    Assesses the list of requests to find the authorization code and constructs the
    payload for token exchange.

    Args:
        requests (list[Request]): A list of HTTP requests to assess.
        redirect_uri (str): The redirect URI used in the authorization request.
        client_id (str): The client ID of the application.
        scope (str): The scope of the access request.
        code_verifier (str): The code verifier used in the PKCE flow.

    Raises:
        Exception: If no authorization code is found in the requests.

    Returns:
        dict[str, str]: The payload dictionary for the token exchange request.
    """
    code = None
    for request in requests:
        if "code=" in request.url and redirect_uri in request.url:
            code = re.search(r"code=([^&]+)", request.url).group(1)
            break
    if not code:
        raise Exception("No code found in the requests.")
    payload = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scope,
        "grant_type": "authorization_code",
        "code": code,
        "code_verifier": code_verifier,
    }
    return payload


def refresh_token_payload(
    client_id: str, redirect_uri: str, scope: str, refresh_token: str
) -> dict[str, str]:
    return {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scope,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }

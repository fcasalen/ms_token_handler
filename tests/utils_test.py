from unittest.mock import Mock, patch

import pytest

import src.ms_token_handler.utils as utils_module
from src.ms_token_handler.utils import (
    assess_requests_get_payload,
    generate_random_uuid,
    get_auth_uri,
    get_params_with_code_challenge,
    is_valid_https_url,
    now,
    refresh_token_payload,
)


def test_is_valid_https_url_returns_true_for_valid_https_url():
    assert is_valid_https_url("https://example.com/path") is True


def test_is_valid_https_url_returns_false_for_invalid_https():
    assert is_valid_https_url("http://example.com/path") is False


def test_is_valid_https_url_returns_false_for_invalid_url():
    assert is_valid_https_url(3213513) is False


def test_get_auth_uri_returns_expected_final_url():
    params = {"client_id": "abc", "scope": "openid profile"}
    authorize_url = "https://login.example.com/authorize"

    result = get_auth_uri(params=params, authorize_url=authorize_url)

    assert (
        result
        == "https://login.example.com/authorize?client_id=abc&scope=openid+profile"
    )


def test_generate_random_uuid_calls_uuid4_and_returns_string():
    with patch.object(utils_module, "uuid4", return_value="my-uuid") as mocked_uuid4:
        result = generate_random_uuid()

    mocked_uuid4.assert_called_once_with()
    assert isinstance(result, str)
    assert result == "my-uuid"


def test_now_calls_datetime_now_with_utc_and_uses_timestamp():
    fake_datetime = Mock(spec=["timestamp"])
    fake_datetime.timestamp.return_value = 1234.5
    fake_datetime_class = Mock(spec=["now"])
    fake_datetime_class.now.return_value = fake_datetime

    with patch.object(utils_module, "datetime", fake_datetime_class):
        result = now()

    fake_datetime_class.now.assert_called_once_with(utils_module.timezone.utc)
    fake_datetime.timestamp.assert_called_once_with()
    assert result == 1234.5


def test_get_params_with_code_challenge_calls_dependencies_and_returns_expected():
    fake_hash = Mock(spec=["digest"])
    fake_hash.digest.return_value = b"digest-value"

    with (
        patch.object(
            utils_module.secrets,
            "token_urlsafe",
            side_effect=["verifier-43", "state-16", "nonce-64"],
        ) as mocked_token_urlsafe,
        patch.object(
            utils_module.hashlib, "sha256", return_value=fake_hash
        ) as mocked_sha256,
        patch.object(
            utils_module.base64, "urlsafe_b64encode", return_value=b"challenge=="
        ) as mocked_b64,
    ):
        params, code_verifier = get_params_with_code_challenge(
            client_id="client-id",
            redirect_uri="https://app.example.com/callback",
            scope="scope-a scope-b",
        )

    assert mocked_token_urlsafe.call_args_list == [
        ((43,),),
        ((16,),),
        ((64,),),
    ]
    mocked_sha256.assert_called_once_with(b"verifier-43")
    fake_hash.digest.assert_called_once_with()
    mocked_b64.assert_called_once_with(b"digest-value")

    assert code_verifier == "verifier-43"
    assert params == {
        "client_id": "client-id",
        "response_type": "code",
        "redirect_uri": "https://app.example.com/callback",
        "scope": "scope-a scope-b",
        "state": "state-16",
        "code_challenge": "challenge",
        "code_challenge_method": "S256",
        "nonce": "nonce-64",
        "client_info": "1",
    }


def test_assess_requests_get_payload_raises_when_no_code_found():
    requests = [
        Mock(url="https://example.com/other?x=1"),
        Mock(url="https://another.example.com/path"),
    ]

    with pytest.raises(Exception, match="No code found in the requests"):
        assess_requests_get_payload(
            requests=requests,
            redirect_uri="https://app.example.com/callback",
            client_id="client-id",
            scope="scope-a",
            code_verifier="verifier",
        )


def test_assess_requests_get_payload_returns_expected_payload():
    requests = [
        Mock(url="https://example.com/other?x=1"),
        Mock(
            url=(
                "https://app.example.com/callback"
                "?state=123&code=my-auth-code&session=abc"
            )
        ),
    ]

    payload = assess_requests_get_payload(
        requests=requests,
        redirect_uri="https://app.example.com/callback",
        client_id="client-id",
        scope="scope-a",
        code_verifier="verifier",
    )

    assert payload == {
        "client_id": "client-id",
        "redirect_uri": "https://app.example.com/callback",
        "scope": "scope-a",
        "grant_type": "authorization_code",
        "code": "my-auth-code",
        "code_verifier": "verifier",
    }


def test_refresh_token_payload_returns_expected_dictionary():
    result = refresh_token_payload(
        client_id="client-id",
        redirect_uri="https://app.example.com/callback",
        scope="scope-a",
        refresh_token="refresh-token",
    )

    assert result == {
        "client_id": "client-id",
        "redirect_uri": "https://app.example.com/callback",
        "scope": "scope-a",
        "grant_type": "refresh_token",
        "refresh_token": "refresh-token",
    }

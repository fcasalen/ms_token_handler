import asyncio
from unittest.mock import AsyncMock, Mock, create_autospec

import httpx
import pytest

from src.ms_token_handler.app_handler._async import APPTokenHandlerAsync
from src.ms_token_handler.app_handler.config import APPConfig
from src.ms_token_handler.driver import Firefox
from src.ms_token_handler.token_store import TokenStore


@pytest.fixture
def mock_inst() -> APPTokenHandlerAsync:
    inst = APPTokenHandlerAsync(
        app_config=APPConfig(
            name="app-a",
            client_id="client-a",
            redirect_uri="https://example.com/callback-a",
            scope="scope-a",
        ),
        webdriver=create_autospec(Firefox, instance=True),
        client=create_autospec(httpx.AsyncClient, instance=True),
    )

    return inst


@pytest.mark.asyncio
async def test_only_one_refresh_occurs(mock_inst: APPTokenHandlerAsync):
    mock_inst.token_store = Mock(spec=TokenStore)
    mock_inst.token_store.is_expired = True
    mock_inst.token_store.access_token = "access_token_a"

    calls = 0

    async def refresh():
        nonlocal calls
        calls += 1
        await asyncio.sleep(0.1)
        mock_inst.token_store.is_expired = False

    mock_inst._refresh_access_token = AsyncMock(side_effect=refresh)

    await asyncio.gather(
        mock_inst.get_token(),
        mock_inst.get_token(),
    )

    assert calls == 1


@pytest.mark.asyncio
async def test_two_refresh_occurs_if_no_lock(mock_inst: APPTokenHandlerAsync):
    mock_inst.token_store = Mock(spec=TokenStore)
    mock_inst.token_store.is_expired = True

    class DummyLock:
        async def __aenter__(self):
            pass

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

    mock_inst._lock = DummyLock()
    calls = 0

    async def refresh():
        nonlocal calls
        calls += 1
        await asyncio.sleep(0.1)
        mock_inst.token_store.is_expired = False

    mock_inst._refresh_access_token = AsyncMock(side_effect=refresh)

    await asyncio.gather(
        mock_inst.get_token(),
        mock_inst.get_token(),
    )

    assert calls == 2

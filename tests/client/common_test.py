import asyncio
from unittest.mock import AsyncMock, Mock, create_autospec, patch

import httpx
import pytest

from src.ms_token_handler.app_handler._async import APPTokenHandlerAsync
from src.ms_token_handler.app_handler.config import APPConfig
from src.ms_token_handler.app_handler.sync import APPTokenHandlerSync
from src.ms_token_handler.client import base
from src.ms_token_handler.client._async import MSTokenHandlerAsync
from src.ms_token_handler.client.sync import MSTokenHandlerSync
from src.ms_token_handler.driver import Firefox


def apps_config() -> dict[str, APPConfig]:
    return {
        "app_a": APPConfig(
            name="AppA",
            client_id="client-a",
            redirect_uri="https://example.com/callback-a",
            scope="scope-a",
            base_url="https://example.com",
        ),
        "app_b": APPConfig(
            name="AppB",
            client_id="client-b",
            redirect_uri="https://example.com/callback-b",
            scope="scope-b",
            base_url="https://example.com",
        ),
    }


def mock_inst(
    ms_token_handler: MSTokenHandlerAsync | MSTokenHandlerSync,
    httpx_client: httpx.AsyncClient | httpx.Client,
) -> MSTokenHandlerAsync | MSTokenHandlerSync:
    mock_driver = create_autospec(Firefox, instance=True)
    mock_driver.requests = ["request-1"]
    mock_client = create_autospec(httpx_client, instance=True)

    inst = ms_token_handler(
        apps_config=apps_config(),
        client=mock_client,
        webdriver=mock_driver,
    )

    return inst


@pytest.mark.parametrize(
    "ms_token_handler, httpx_client",
    [
        (MSTokenHandlerAsync, httpx.AsyncClient),
        (MSTokenHandlerSync, httpx.Client),
    ],
)
class TestCommon:
    def test_init(
        self,
        ms_token_handler: MSTokenHandlerAsync | MSTokenHandlerSync,
        httpx_client: httpx.AsyncClient | httpx.Client,
    ):
        inst = mock_inst(ms_token_handler, httpx_client)
        if isinstance(inst, MSTokenHandlerAsync):
            app_type = APPTokenHandlerAsync
        else:
            app_type = APPTokenHandlerSync
        assert isinstance(inst.apps["app_a"], app_type)
        assert isinstance(inst.apps["app_b"], app_type)
        assert inst.apps.keys() == {"app_a", "app_b"}
        assert isinstance(inst.client, httpx_client)
        assert isinstance(inst.webdriver, Firefox)

    def test_close(
        self,
        ms_token_handler: MSTokenHandlerAsync | MSTokenHandlerSync,
        httpx_client: httpx.AsyncClient | httpx.Client,
    ):
        inst = mock_inst(ms_token_handler, httpx_client)
        if isinstance(inst, MSTokenHandlerAsync):
            asyncio.run(inst.close())
            inst.client.aclose.assert_awaited_once()
        else:
            inst.close()
            inst.client.close.assert_called_once()
        inst.webdriver.quit.assert_called_once()

    def test_context_manager(
        self,
        ms_token_handler: MSTokenHandlerAsync | MSTokenHandlerSync,
        httpx_client: httpx.AsyncClient | httpx.Client,
    ):
        mock_driver = create_autospec(Firefox, instance=True)
        mock_driver.requests = []
        with patch.object(base, "get_driver", return_value=mock_driver):
            inst = ms_token_handler(
                apps_config=apps_config(),
            )
            assert inst.client.base_url == httpx.URL("")
        if isinstance(inst, MSTokenHandlerAsync):
            inst.close = AsyncMock(return_value=None)

            async def _run_context():
                async with inst as entered:
                    assert entered is inst

            asyncio.run(_run_context())

            inst.close.assert_awaited_once_with()
        else:
            inst.close = Mock(return_value=None)
            with inst as entered:
                assert entered is inst
            inst.close.assert_called_once_with()

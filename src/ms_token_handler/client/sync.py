from dataclasses import dataclass
from types import TracebackType

import httpx

from ..app_handler.sync import APPTokenHandlerSync
from .base import MSTokenHandlerBase


@dataclass
class MSTokenHandlerSync(MSTokenHandlerBase):
    """
    MSTokenHandlerSync is a synchronous class that handles the retrieval and
    refreshing of access tokens for Microsoft services using the OAuth 2.0
    authorization code flow with PKCE, using synchronous HTTP requests and
    SeleniumWire WebDriver for browser automation.

    Args:
        apps_config (dict[str, APPConfig]): A dictionary of application configurations,
            where each key is the application name and the value is an instance
            of APPConfig containing the client ID, redirect URI, and scope.
        browser_type (BrowserType, optional): The type of browser to use for
            SeleniumWire WebDriver. Supported values are BrowserType.FIREFOX,
            BrowserType.CHROME, BrowserType.EDGE, and BrowserType.SAFARI.
            Defaults to BrowserType.FIREFOX. It will be ignored if a webdriver instance
                is provided.
        webdriver (Firefox | Chrome | Edge | Safari, optional): An instance of a
            SeleniumWire WebDriver for the specified browser type. If not provided, a
            new SeleniumWire WebDriver instance will be created based on the specified
            browser_type.
        client (httpx.Client, optional): An instance of a synchronous HTTP client
            from the httpx library, which is used to make HTTP requests to the
            Microsoft token endpoint. If not provided, a new instance of
            httpx.Client will be created with a default timeout of 20 seconds for
            requests and 5 seconds for connection attempts.
    """

    client: httpx.Client = None

    def __post_init__(self):
        super().__post_init__()
        if self.client is None:
            self.client = httpx.Client(timeout=httpx.Timeout(20.0, connect=5.0))
        self.apps = {
            app_name: APPTokenHandlerSync(
                app_config=app_config,
                webdriver=self.webdriver,
                client=self.client,
            )
            for app_name, app_config in self.apps_config.items()
        }

    def close(self) -> None:
        """Closes the HTTP client and Selenium WebDriver."""
        self.webdriver.quit()
        self.client.close()

    def __enter__(self) -> "MSTokenHandlerSync":
        """Enters the runtime context related to this object.

        Returns:
            MSTokenHandlerSync: The instance of the MSTokenHandlerSync.
        """
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Exits the runtime context and closes the underlying Client.

        Args:
            exc_type (type[BaseException] | None): The exception type.
            exc_value (BaseException | None): The exception instance.
            traceback (TracebackType | None): The traceback object.
        """
        self.close()

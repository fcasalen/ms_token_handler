from dataclasses import dataclass

from ..app_handler.config import APPConfig
from ..driver import BrowserType, Chrome, Edge, Firefox, Safari, get_driver


@dataclass
class MSTokenHandlerBase:
    """
    MSTokenHandlerBase is a base class that handles the retrieval and
    refreshing of access tokens for Microsoft services using the OAuth 2.0
    authorization code flow with PKCE, using HTTP requests and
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

    Raises:
        Exception: If the apps dictionary is empty or contains invalid
            configurations or if the browser_type is not supported.
    """

    apps_config: dict[str, APPConfig]
    browser_type: BrowserType = BrowserType.FIREFOX
    webdriver: Firefox | Chrome | Edge | Safari = None

    def __post_init__(self) -> None:
        assert isinstance(self.apps_config, dict), (
            "Apps_config must be a dictionary of app names to APPConfig instances."
        )
        assert all(isinstance(app, APPConfig) for app in self.apps_config.values()), (
            "All values in the apps_config dictionary must be instances of APPConfig."
        )
        assert all(isinstance(app_name, str) for app_name in self.apps_config.keys()), (
            "All keys in the apps_config dictionary must be strings representing app "
            "names."
        )
        assert self.apps_config is not None and len(self.apps_config) > 0, (
            "No applications configured in apps_config. Please provide at least one "
            "application configuration."
        )
        if self.webdriver is None:
            self.webdriver = get_driver(self.browser_type)

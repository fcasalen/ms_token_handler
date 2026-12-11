from dataclasses import dataclass

from ..driver import Chrome, Edge, Firefox, Safari
from ..token_store import TokenStore
from .config import APPConfig


@dataclass
class APPTokenHandlerBase:
    """
    Base class that handles the retrieval and refreshing of access tokens for a
    specific Microsoft application using the OAuth 2.0 authorization code flow
    with PKCE, using HTTP requests and Selenium WebDriver for browser
    automation.

    Args:
        app_config (APPConfig): The configuration object for the application.
        webdriver (Firefox | Chrome | Edge | Safari): An instance of a Selenium
            WebDriver for the specified browser type, which is used to automate
            the browser interactions required for the OAuth 2.0 authorization
            code flow.
    """

    app_config: APPConfig
    webdriver: Firefox | Chrome | Edge | Safari

    def __post_init__(self):
        self.token_store: TokenStore = None

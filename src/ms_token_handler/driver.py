import warnings
from enum import Enum

from pyparsing import PyparsingDeprecationWarning

warnings.filterwarnings(
    "ignore",
    message="pkg_resources is deprecated as an API.*",
    category=UserWarning,
)

warnings.filterwarnings(
    "ignore",
    message="'leaveWhitespace' deprecated - use 'leave_whitespace'",
    category=PyparsingDeprecationWarning,
)

from selenium.webdriver.chrome.options import Options as ChromeOptions  # noqa: E402
from selenium.webdriver.edge.options import Options as EdgeOptions  # noqa: E402
from selenium.webdriver.firefox.options import Options as FirefoxOptions  # noqa: E402
from selenium.webdriver.safari.options import Options as SafariOptions  # noqa: E402
from seleniumwire.request import Request  # noqa: E402
from seleniumwire.webdriver import Chrome, Edge, Firefox, Safari  # noqa: E402


class BrowserType(Enum):
    FIREFOX = "firefox"
    CHROME = "chrome"
    EDGE = "edge"
    SAFARI = "safari"


def get_driver(browser_type: BrowserType) -> Firefox | Chrome | Edge | Safari:
    """
    Creates and returns a SeleniumWire WebDriver instance for the specified browser
    type. The driver will be configured to run in headless mode.

    Args:
        browser_type (BrowserType): The type of browser for which to create the
            WebDriver instance. Supported values are BrowserType.FIREFOX,
            BrowserType.CHROME, BrowserType.EDGE, and BrowserType.SAFARI.

    Raises:
        Exception: If browser_type is not supported.

    Returns:
        Firefox | Chrome | Edge | Safari: A SeleniumWire WebDriver instance for the
            first successfully initialized browser.
    """
    assert isinstance(browser_type, BrowserType), (
        "Invalid browser type provided. Must be an instance of BrowserType Enum."
    )
    if browser_type == BrowserType.FIREFOX:
        options = FirefoxOptions()
        options.add_argument("-headless")
        return Firefox(options=options)
    elif browser_type == BrowserType.CHROME:
        chrome_options = ChromeOptions()
        chrome_options.add_argument("-headless")
        return Chrome(options=chrome_options)
    elif browser_type == BrowserType.EDGE:
        edge_options = EdgeOptions()
        edge_options.add_argument("-headless")
        return Edge(options=edge_options)
    elif browser_type == BrowserType.SAFARI:
        safari_options = SafariOptions()
        safari_options.add_argument("-headless")
        return Safari(options=safari_options)


__all__ = ["get_driver", "BrowserType", "Request"]

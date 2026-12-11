from unittest.mock import Mock, patch

import pytest
from seleniumwire.webdriver import Chrome, Edge, Firefox, Safari

from src.ms_token_handler.driver import BrowserType, get_driver


def test_get_driver_returns_firefox_driver():
    firefox_options = Mock(spec=["add_argument"])
    firefox_driver = Mock(spec=Firefox)

    with (
        patch(
            "src.ms_token_handler.driver.FirefoxOptions", return_value=firefox_options
        ) as mocked_firefox_options,
        patch(
            "src.ms_token_handler.driver.Firefox", return_value=firefox_driver
        ) as mocked_firefox,
    ):
        result = get_driver(BrowserType.FIREFOX)

    assert result is firefox_driver
    mocked_firefox_options.assert_called_once_with()
    firefox_options.add_argument.assert_called_once_with("-headless")
    mocked_firefox.assert_called_once_with(options=firefox_options)


def test_get_driver_returns_chrome_driver_after_firefox_failure():
    firefox_options = Mock(spec=["add_argument"])
    chrome_options = Mock(spec=["add_argument"])
    chrome_driver = Mock(spec=Chrome)

    with (
        patch(
            "src.ms_token_handler.driver.FirefoxOptions", return_value=firefox_options
        ),
        patch(
            "src.ms_token_handler.driver.Firefox",
            side_effect=Exception("firefox failed"),
        ),
        patch(
            "src.ms_token_handler.driver.ChromeOptions", return_value=chrome_options
        ) as mocked_chrome_options,
        patch(
            "src.ms_token_handler.driver.Chrome", return_value=chrome_driver
        ) as mocked_chrome,
    ):
        result = get_driver(BrowserType.CHROME)

    assert result is chrome_driver
    mocked_chrome_options.assert_called_once_with()
    chrome_options.add_argument.assert_called_once_with("-headless")
    mocked_chrome.assert_called_once_with(options=chrome_options)


def test_get_driver_returns_edge_driver_after_firefox_and_chrome_failures():
    firefox_options = Mock(spec=["add_argument"])
    chrome_options = Mock(spec=["add_argument"])
    edge_options = Mock(spec=["add_argument"])
    edge_driver = Mock(spec=Edge)

    with (
        patch(
            "src.ms_token_handler.driver.FirefoxOptions", return_value=firefox_options
        ),
        patch(
            "src.ms_token_handler.driver.Firefox",
            side_effect=Exception("firefox failed"),
        ),
        patch("src.ms_token_handler.driver.ChromeOptions", return_value=chrome_options),
        patch(
            "src.ms_token_handler.driver.Chrome", side_effect=Exception("chrome failed")
        ),
        patch(
            "src.ms_token_handler.driver.EdgeOptions", return_value=edge_options
        ) as mocked_edge_options,
        patch(
            "src.ms_token_handler.driver.Edge", return_value=edge_driver
        ) as mocked_edge,
    ):
        result = get_driver(BrowserType.EDGE)

    assert result is edge_driver
    mocked_edge_options.assert_called_once_with()
    edge_options.add_argument.assert_called_once_with("-headless")
    mocked_edge.assert_called_once_with(options=edge_options)


def test_get_driver_returns_safari_driver_after_previous_failures():
    firefox_options = Mock(spec=["add_argument"])
    chrome_options = Mock(spec=["add_argument"])
    edge_options = Mock(spec=["add_argument"])
    safari_options = Mock(spec=["add_argument"])
    safari_driver = Mock(spec=Safari)

    with (
        patch(
            "src.ms_token_handler.driver.FirefoxOptions", return_value=firefox_options
        ),
        patch(
            "src.ms_token_handler.driver.Firefox",
            side_effect=Exception("firefox failed"),
        ),
        patch("src.ms_token_handler.driver.ChromeOptions", return_value=chrome_options),
        patch(
            "src.ms_token_handler.driver.Chrome", side_effect=Exception("chrome failed")
        ),
        patch("src.ms_token_handler.driver.EdgeOptions", return_value=edge_options),
        patch("src.ms_token_handler.driver.Edge", side_effect=Exception("edge failed")),
        patch(
            "src.ms_token_handler.driver.SafariOptions", return_value=safari_options
        ) as mocked_safari_options,
        patch(
            "src.ms_token_handler.driver.Safari", return_value=safari_driver
        ) as mocked_safari,
    ):
        result = get_driver(BrowserType.SAFARI)

    assert result is safari_driver
    mocked_safari_options.assert_called_once_with()
    safari_options.add_argument.assert_called_once_with("-headless")
    mocked_safari.assert_called_once_with(options=safari_options)


def test_get_driver_raises_final_error_when_all_drivers_fail():
    firefox_options = Mock(spec=["add_argument"])
    chrome_options = Mock(spec=["add_argument"])
    edge_options = Mock(spec=["add_argument"])
    safari_options = Mock(spec=["add_argument"])

    with (
        patch(
            "src.ms_token_handler.driver.FirefoxOptions", return_value=firefox_options
        ),
        patch(
            "src.ms_token_handler.driver.Firefox",
            side_effect=Exception("firefox failed"),
        ),
        patch("src.ms_token_handler.driver.ChromeOptions", return_value=chrome_options),
        patch(
            "src.ms_token_handler.driver.Chrome", side_effect=Exception("chrome failed")
        ),
        patch("src.ms_token_handler.driver.EdgeOptions", return_value=edge_options),
        patch("src.ms_token_handler.driver.Edge", side_effect=Exception("edge failed")),
        patch("src.ms_token_handler.driver.SafariOptions", return_value=safari_options),
        patch(
            "src.ms_token_handler.driver.Safari", side_effect=Exception("safari failed")
        ),
    ):
        with pytest.raises(
            Exception,
            match="Invalid browser type provided. "
            "Must be an instance of BrowserType Enum.",
        ):
            get_driver("unsupported_browser")

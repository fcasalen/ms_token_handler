from src import ms_token_handler


def test_package_exports():
    """Ensure all expected classes are exposed in __all__ and are accessible."""
    expected_exports = [
        "MSTokenHandlerAsync",
        "MSTokenHandlerSync",
        "APPConfig",
        "APPsConfig",
        "BrowserType",
        "get_apps_config",
        "get_apps_config_file_path",
    ]
    assert ms_token_handler.__all__ == expected_exports
    for export in ms_token_handler.__all__:
        assert hasattr(ms_token_handler, export), (
            f"'{export}' is listed in __all__, but it was not imported "
            f"or defined in ms_token_handler/__init__.py!"
        )

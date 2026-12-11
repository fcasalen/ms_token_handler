## ms_token_handler
![coverage](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffcasalen%2Fms_token_handler%2Frefs%2Fheads%2Fmain%2Fcoverage_state.json&query=%24.totals.percent_covered_display&suffix=%25&label=coverage
)
![versions](https://img.shields.io/badge/python-3.11+-blue)
[![license](https://img.shields.io/badge/license-MIT-green)](./LICENSE)

A simple Python package to handle Microsoft OAuth2 token retrieval and management using Selenium WebDriver. It won't require password, but it will require a valid browser installation (e.g., Chrome, Firefox, Edge or Safari) and that the browser was logged one time with the Microsoft account that will be used to retrieve the token.

## Requirements
- A valid browser installation (Chrome, Firefox, Edge or Safari).

## Installation
```bash
pip install git+https://github.com/fcasalen/ms_token_handler.git
```

## Usage Examples
async usage example:
```python
from ms_token_handler import MSTokenHandlerAsync, APPConfig, APPsConfig, get_apps_config, get_apps_config_file_path
import asyncio

async def main_async():
    # in case you have a json configuration file for your apps
    config = get_apps_config()

    # in case you want to pass the apps configuration directly
    # check if the default base_url works for your Microsoft app configuration or provide it explicitly if needed

    config = APPsConfig(
        apps_config={
            "app_1": APPConfig( #it accepts additional keyword arguments as well
                name="app_1",
                scope="your_scope_for_app_1",
                client_id="client_id_for_app_1",
                redirect_uri="redirect_uri_for_app_1",
            ),
        }
    )
    msth = MSTokenHandlerAsync(apps_config=config.apps_config)
    token = await msth.apps['app_1'].get_token()
    print("token for app_1", token)
    await msth.close()

if __name__ == "__main__":
    asyncio.run(main_async())
```

sync usage example:
```python
from ms_token_handler import MSTokenHandlerSync, APPConfig

def main_sync():
    msth = MSTokenHandlerSync(
        apps_config={
            "app_1": APPConfig(
                name="app_1",
                scope="your_scope_for_app_1",
                client_id="client_id_for_app_1",
                redirect_uri="redirect_uri_for_app_1",
            ),
        },
    )
    token = msth.apps['app_1'].get_token()
    print("token for app_1", token)
    msth.close()

if __name__ == "__main__":
    main_sync()
```
You can also use context_manager to automatically close the driver after usage (also valid for async usage):
```python
from ms_token_handler import MSTokenHandlerSync, APPConfig

def main():
    with MSTokenHandlerSync(
        apps_config={
            "app_1": APPConfig(
                name="app_1",
                scope="scope_for_app_1",
                client_id="client_id_for_app_1",
                redirect_uri="redirect_uri_for_app_1",
            )
        },
    ) as token_handler:
        token = token_handler.apps["app_1"].get_token()
        print("token for app_1", token)

if __name__ == "__main__":
    main()
```

## Notes
You can use it to handle more than one app, just add more entries to the `apps` dictionary with the corresponding `APPConfig`.
You can pass your own client and webdriver options to the `MSTokenHandlerSync` or `MSTokenHandlerAsync` constructor. Check the documentation for more details.
By default, the package will use Firefox as the browser driver, but you can change it to Chrome, Edge or Safari by setting the `browser` parameter in the `MSTokenHandlerSync` or `MSTokenHandlerAsync` constructor. Just import BrowserType from ms_token_handler:
```python
from ms_token_handler import BrowserType

msth = MSTokenHandlerSync(
    apps_config={
        "app_1": APPConfig(
            name="app_1",
            scope="your_scope_for_app_1",
            client_id="client_id_for_app_1",
            redirect_uri="redirect_uri_for_app_1",
        ),
    },
    browser=BrowserType.CHROME
)
```

## Development
Feel free to contribute! Fork the repository, make your changes, and submit a pull request.

Run the following commands to set up pre-commit hooks for code quality and security checks and to check for any secrets in the codebase before committing.

```bash
pre-commit install
detect-secrets scan > .secrets.baseline
```

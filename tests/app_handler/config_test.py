import json
from pathlib import Path

import pytest

from src.ms_token_handler.app_handler.config import (
    APPConfig,
    APPsConfig,
    get_apps_config,
    get_apps_config_file_path,
)


class TestBase:
    """Test cases for the Base configuration model."""

    def test_creation_with_required_fields(self):
        """Test creating a Base instance with required fields."""
        base = APPConfig(
            name="MyApp",
            client_id="test-client-id",
            redirect_uri="https://example.com/callback",
            scope="openid profile email",
            base_url="https://example.com",
            authorize_endpoint="https://another.com/authorize",
            token_endpoint="https://another.com/token",
        )
        assert base.model_dump() == {
            "name": "MyApp",
            "client_id": "test-client-id",
            "redirect_uri": "https://example.com/callback",
            "scope": "openid profile email",
            "base_url": "https://example.com",
            "authorize_endpoint": "https://another.com/authorize",
            "token_endpoint": "https://another.com/token",
        }

    def test_creation_with_keywords(self):
        """Test creating a Base instance with additional keywords."""
        base = APPConfig(
            name="MyApp",
            client_id="test-client-id",
            redirect_uri="https://example.com/callback",
            scope="openid profile email",
            base_url="https://example.com",
            environment="production",
        )
        assert base.model_dump() == {
            "name": "MyApp",
            "client_id": "test-client-id",
            "redirect_uri": "https://example.com/callback",
            "scope": "openid profile email",
            "environment": "production",
            "base_url": "https://example.com",
            "authorize_endpoint": "https://example.com/authorize",
            "token_endpoint": "https://example.com/token",
        }

    def test_model_dump(self):
        """Test model_dump method returns all required fields plus keywords."""
        base = APPConfig(
            name="MyApp",
            client_id="test-client-id",
            redirect_uri="https://example.com/callback",
            scope="openid profile email",
            custom_field="custom_value",
            base_url="https://example.com",
        )
        result = base.model_dump()

        assert result == {
            "name": "MyApp",
            "client_id": "test-client-id",
            "redirect_uri": "https://example.com/callback",
            "scope": "openid profile email",
            "custom_field": "custom_value",
            "base_url": "https://example.com",
            "authorize_endpoint": "https://example.com/authorize",
            "token_endpoint": "https://example.com/token",
        }

    def test_missing_required_field_client_id(self):
        """Test that Base raises error when client_id is missing."""
        with pytest.raises(ValueError):
            APPConfig(
                redirect_uri="https://example.com/callback",
                scope="openid profile email",
            )

    def test_missing_required_field_redirect_uri(self):
        """Test that Base raises error when redirect_uri is missing."""
        with pytest.raises(ValueError):
            APPConfig(client_id="test-client-id", scope="openid profile email")

    def test_missing_required_field_scope(self):
        """Test that Base raises error when scope is missing."""
        with pytest.raises(ValueError):
            APPConfig(
                client_id="test-client-id", redirect_uri="https://example.com/callback"
            )


class TestAPPsConfig:
    """Test cases for the APPsConfig container model."""

    def test_creation_empty(self):
        """Test creating an empty APPsConfig."""
        config = APPsConfig()
        assert config.apps_config == {}
        assert isinstance(config.apps_config, dict)

    def test_creation_with_apps(self):
        """Test creating APPsConfig with multiple apps."""
        app1 = APPConfig(
            name="App1",
            client_id="app1-client-id",
            redirect_uri="https://app1.example.com/callback",
            scope="openid profile email",
            base_url="https://app1.example.com",
        )
        app2 = APPConfig(
            name="App2",
            client_id="app2-client-id",
            redirect_uri="https://app2.example.com/callback",
            scope="openid profile email phone",
            base_url="https://app2.example.com",
            tenant_id="tenant-2",
        )
        config = APPsConfig(apps_config={"app1": app1, "app2": app2})
        assert config.apps_config == {
            "app1": app1,
            "app2": app2,
        }

    def test_add_app(self):
        """Test adding an app to APPsConfig."""
        config = APPsConfig()
        app = APPConfig(
            name="NewApp",
            client_id="new-app-client-id",
            redirect_uri="https://newapp.example.com/callback",
            scope="openid profile",
        )
        config.apps_config["new_app"] = app
        assert config.apps_config == {"new_app": app}

    def test_model_dump(self):
        """Test model_dump method returns all required fields plus keywords."""
        base = APPsConfig(
            apps_config={
                "test_app": APPConfig(
                    name="MyApp",
                    client_id="test-client-id",
                    redirect_uri="https://example.com/callback",
                    scope="openid profile email",
                    custom_field="custom_value",
                    base_url="https://example.com",
                )
            }
        )
        assert base.model_dump() == {
            "apps_config": {
                "test_app": {
                    "name": "MyApp",
                    "client_id": "test-client-id",
                    "redirect_uri": "https://example.com/callback",
                    "scope": "openid profile email",
                    "custom_field": "custom_value",
                    "base_url": "https://example.com",
                    "authorize_endpoint": "https://example.com/authorize",
                    "token_endpoint": "https://example.com/token",
                }
            }
        }


class TestGetAppsConfig:
    """Test cases for the get_apps_config and get_apps_config_file_path functions."""

    def test_get_apps_config(self, tmp_path: Path):
        """Test retrieving the apps configuration."""
        file = tmp_path / "ms_token_handler.txt"
        config_file = tmp_path / "apps_config.json"
        data = {
            "apps_config": {
                "app1": {
                    "name": "App1",
                    "client_id": "app1-client-id",
                    "redirect_uri": "https://app1.example.com/callback",
                    "scope": "openid profile email",
                    "base_url": "https://app1.example.com",
                    "tenant_id": "tenant-1",
                },
                "app2": {
                    "name": "App2",
                    "client_id": "app2-client-id",
                    "redirect_uri": "https://app2.example.com/callback",
                    "scope": "openid profile email",
                    "base_url": "https://app2.example.com",
                },
            }
        }
        file.write_text(
            str(config_file)
        )  # Save the path to the config file in the token handler file
        config_file.write_text(
            json.dumps(data)
        )  # Create the actual JSON file for the configuration
        config = get_apps_config(config_handler_folder=tmp_path)
        assert isinstance(config, APPsConfig)
        assert config.model_dump() == {
            "apps_config": {
                "app1": {
                    "name": "App1",
                    "client_id": "app1-client-id",
                    "redirect_uri": "https://app1.example.com/callback",
                    "scope": "openid profile email",
                    "base_url": "https://app1.example.com",
                    "tenant_id": "tenant-1",
                    "authorize_endpoint": "https://app1.example.com/authorize",
                    "token_endpoint": "https://app1.example.com/token",
                },
                "app2": {
                    "name": "App2",
                    "client_id": "app2-client-id",
                    "redirect_uri": "https://app2.example.com/callback",
                    "scope": "openid profile email",
                    "base_url": "https://app2.example.com",
                    "authorize_endpoint": "https://app2.example.com/authorize",
                    "token_endpoint": "https://app2.example.com/token",
                },
            }
        }

    def test_get_apps_config_file_path(self, tmp_path: Path):
        """Test retrieving the apps configuration file path."""
        file = tmp_path / "ms_token_handler.txt"
        file.write_text("any_path")
        path = get_apps_config_file_path(config_handler_folder=tmp_path)
        assert path == "any_path"

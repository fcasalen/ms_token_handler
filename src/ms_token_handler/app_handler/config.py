from pydantic import BaseModel, ConfigDict
from write_config_path_to_project_root import handler


class APPConfig(BaseModel):
    """Configuration for a Microsoft App.

    Args:
        name (str): The name of the application.
        client_id (str): The client ID of the app.
        redirect_uri (str): The redirect URI for the app.
        scope (str): The scope of the app.
        base_url (str): The base URL for the Microsoft token endpoint, which is
            used to exchange the authorization code for an access token and
            refresh token. If you have a tenant-specific endpoint, you can provide it
            here.
        authorize_endpoint (str): The URL for the Microsoft authorization endpoint,
            which is used to initiate the authorization flow. If passed in full URL
            form, it will be used as is, otherwise it will be appended to the base URL.
        token_endpoint (str): The URL for the Microsoft token endpoint, which is
            used to exchange the authorization code for an access token and
            refresh token. If passed in full URL form, it will be used as is,
            otherwise it will be appended to the base URL.
        __pydantic_extra__ (dict[str, str], optional): Additional keyword arguments for
                    the app.
    """

    model_config = ConfigDict(extra="allow")
    name: str
    client_id: str
    redirect_uri: str
    scope: str
    base_url: str = "https://login.microsoftonline.com/common/oauth2/v2.0"
    authorize_endpoint: str = "authorize"
    token_endpoint: str = "token"

    __pydantic_extra__: dict[str, str] = None

    def model_post_init(self, context):
        if "://" not in self.authorize_endpoint:
            self.authorize_endpoint = f"{self.base_url}/{self.authorize_endpoint}"
        if "://" not in self.token_endpoint:
            self.token_endpoint = f"{self.base_url}/{self.token_endpoint}"


class APPsConfig(BaseModel):
    """Configuration for multiple Microsoft Apps.

    Args:
        apps_config (dict[str, APPConfig]): A dictionary of Microsoft App
            configurations.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)
    apps_config: dict[str, APPConfig] = {}


def get_apps_config(
    config_name: str = "ms_token_handler", config_handler_folder: str = None
) -> APPsConfig:
    """Retrieve the apps configuration saved in a json file in home directory.

    Args:
        config_name (str, optional): The name of the file that contains the
            configuration JSON path. Defaults to "ms_token_handler". If you provide a
            different name, it will be used instead (in case you have multiple
            configuration files).
        config_handler_folder (str, optional): The folder containing where to save the
            paths for the configuration files. Defaults to None, which means the paths
            will be saved in the user's home directory.

    Returns:
        APPsConfig: The app configurations as an APPsConfig instance.
    """
    return handler.get_config(
        config_name=config_name,
        config_handler_folder=config_handler_folder,
        config_class=APPsConfig,
    )


def get_apps_config_file_path(
    config_name: str = "ms_token_handler", config_handler_folder: str = None
) -> str:
    """Retrieve the file path of the apps configuration JSON file.

    Args:
        config_name (str, optional): The name of the file that contains the
            configuration JSON path. Defaults to "ms_token_handler". If you provide a
            different name, it will be used instead (in case you have multiple
            configuration files).
        config_handler_folder (str, optional): The folder containing where to save the
            paths for the configuration files. Defaults to None, which means the paths
            will be saved in the user's home directory.

    Returns:
        str: The file path to the apps configuration JSON file.
    """
    return handler.get_config_path(
        config_name=config_name, config_handler_folder=config_handler_folder
    )

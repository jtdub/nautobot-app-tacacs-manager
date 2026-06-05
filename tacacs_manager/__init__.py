"""App declaration for tacacs_manager."""

# Metadata is inherited from Nautobot. If not including Nautobot in the environment, this should be added
from importlib import metadata

from nautobot.apps import NautobotAppConfig

__version__ = metadata.version(__name__)


class TacacsManagerConfig(NautobotAppConfig):
    """App configuration for the tacacs_manager app."""

    name = "tacacs_manager"
    verbose_name = "Tacacs Manager"
    version = __version__
    author = "James Williams"
    description = "Manage tac_plus-ng TACACS+ AAA configuration and deploy it over SSH."
    base_url = "tacacs-manager"
    min_version = "3.0.0"
    max_version = "3.99.99"
    required_settings = []
    default_settings = {
        # Defaults used when a TacacsServer does not override them.
        "default_ssh_port": 22,
        "default_reload_command": "systemctl reload tac_plus-ng",
    }
    docs_view_name = "plugins:tacacs_manager:docs"
    searchable_models = []


config = TacacsManagerConfig  # pylint:disable=invalid-name

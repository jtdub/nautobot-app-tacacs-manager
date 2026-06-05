"""Navigation menu for the TACACS Manager app."""

from nautobot.apps.ui import NavMenuAddButton, NavMenuGroup, NavMenuItem, NavMenuTab


def _item(model, label):
    """Build a nav item (+ add button) for a registered UIViewSet model."""
    return NavMenuItem(
        link=f"plugins:tacacs_manager:{model}_list",
        name=label,
        permissions=[f"tacacs_manager.view_{model}"],
        buttons=(
            NavMenuAddButton(
                link=f"plugins:tacacs_manager:{model}_add",
                permissions=[f"tacacs_manager.add_{model}"],
            ),
        ),
    )


menu_items = (
    NavMenuTab(
        name="Apps",
        groups=(
            NavMenuGroup(
                name="TACACS Manager",
                weight=150,
                items=(
                    _item("tacacsserver", "Servers"),
                    _item("tacacsclient", "Clients"),
                    _item("tacacsuser", "Users"),
                    _item("tacacsgroup", "Groups"),
                    _item("tacacsprofile", "Profiles"),
                    _item("tacacsrule", "Rules"),
                ),
            ),
        ),
    ),
)

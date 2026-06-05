"""Template extensions: surface a device's TACACS client config on the Device detail page."""

from nautobot.apps.ui import TemplateExtension


class DeviceTacacsClientExtension(TemplateExtension):
    """Adds a 'TACACS' panel to the right column of the dcim.Device detail view."""

    model = "dcim.device"

    def right_page(self):
        client = getattr(self.context["object"], "tacacs_client", None)
        return self.render(
            "tacacs_manager/device_tacacs_panel.html",
            extra_context={"client": client},
        )


template_extensions = [DeviceTacacsClientExtension]

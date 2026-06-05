"""Data models for the TACACS Manager app.

These models are the source of truth for tac_plus-ng AAA configuration. A Nautobot Job
renders them into a tac_plus-ng `aaa.cfg` include and deploys it to the server (see jobs.py).

Authentication is handled externally by the server (local Linux via MAVIS->PAM), so user
*passwords are never stored here* — users are modeled only for *authorization* (group
membership -> profile mapping via the ruleset).
"""

from django.core.exceptions import ValidationError
from django.db import models
from nautobot.apps.models import OrganizationalModel, PrimaryModel, StatusField, extras_features


@extras_features(
    "custom_fields", "custom_validators", "export_templates", "graphql", "relationships", "webhooks", "statuses"
)
class TacacsServer(PrimaryModel):
    """A tac_plus-ng server (a Linux host) that this app deploys configuration to."""

    name = models.CharField(max_length=255, unique=True)
    hostname = models.CharField(
        max_length=255,
        help_text="DNS name or IP address used to SSH to the server.",
    )
    ssh_port = models.PositiveIntegerField(default=22)
    config_dir = models.CharField(
        max_length=255,
        default="/etc/tac_plus-ng",
        help_text="Directory on the server holding the tac_plus-ng config and the rendered include.",
    )
    include_filename = models.CharField(
        max_length=255,
        default="aaa.cfg",
        help_text="Filename of the rendered AAA include (the base config must `include` this file).",
    )
    base_config_filename = models.CharField(
        max_length=255,
        default="tac_plus-ng.cfg",
        help_text="Filename of the static base config (in config_dir) used for context-aware `-P` syntax checks.",
    )
    binary_path = models.CharField(
        max_length=255,
        default="tac_plus-ng",
        help_text="Path to the tac_plus-ng binary, used for the `-P` syntax check.",
    )
    reload_command = models.CharField(
        max_length=255,
        default="systemctl reload tac_plus-ng",
        help_text="Command run on the server to reload the daemon (sends SIGHUP).",
    )
    secrets_group = models.ForeignKey(
        to="extras.SecretsGroup",
        on_delete=models.PROTECT,
        related_name="tacacs_servers",
        help_text="Secrets Group providing the SSH username + private key for deployment.",
    )
    status = StatusField(blank=False, null=False)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        """Meta attributes."""

        ordering = ["name"]
        verbose_name = "TACACS server"
        verbose_name_plural = "TACACS servers"

    def __str__(self):
        """Return the string representation."""
        return self.name


@extras_features("custom_fields", "custom_validators", "export_templates", "graphql", "relationships", "webhooks")
class TacacsGroup(OrganizationalModel):
    """A tac_plus-ng `group` template that users (or other groups) are members of."""

    name = models.CharField(max_length=255, unique=True)
    description = models.CharField(max_length=255, blank=True)
    parent = models.ForeignKey(
        to="self",
        on_delete=models.PROTECT,
        related_name="children",
        blank=True,
        null=True,
        help_text="Optional parent group for nested membership.",
    )

    class Meta:
        """Meta attributes."""

        ordering = ["name"]
        verbose_name = "TACACS group"
        verbose_name_plural = "TACACS groups"

    def __str__(self):
        """Return the string representation."""
        return self.name

    def clean(self):
        """Validate that the group is not its own parent."""
        super().clean()
        if self.parent and self.parent == self:
            raise ValidationError({"parent": "A group cannot be its own parent."})


@extras_features("custom_fields", "custom_validators", "export_templates", "graphql", "relationships", "webhooks")
class TacacsProfile(PrimaryModel):
    """A tac_plus-ng `profile` — an authorization script granting privileges/commands."""

    name = models.CharField(max_length=255, unique=True)
    script = models.TextField(
        help_text="Body of the profile's `script { ... }` block (e.g. service/cmd/priv-lvl logic).",
    )
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        """Meta attributes."""

        ordering = ["name"]
        verbose_name = "TACACS profile"
        verbose_name_plural = "TACACS profiles"

    def __str__(self):
        """Return the string representation."""
        return self.name


@extras_features("custom_fields", "custom_validators", "export_templates", "graphql", "relationships", "webhooks")
class TacacsUser(PrimaryModel):
    """A tac_plus-ng `user` modeled for authorization only (no password — PAM authenticates)."""

    username = models.CharField(max_length=255, unique=True)
    groups = models.ManyToManyField(
        to=TacacsGroup,
        related_name="users",
        blank=True,
        help_text="Groups this user is a `member` of (drives profile assignment in the ruleset).",
    )
    enabled = models.BooleanField(default=True)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        """Meta attributes."""

        ordering = ["username"]
        verbose_name = "TACACS user"
        verbose_name_plural = "TACACS users"

    def __str__(self):
        """Return the string representation."""
        return self.username


@extras_features("custom_fields", "custom_validators", "export_templates", "graphql", "relationships", "webhooks")
class TacacsClient(PrimaryModel):
    """A TACACS+ client (NAS) — a 1:1 extension of an existing dcim.Device.

    The client's source address is derived from the Device's primary IP unless `address`
    overrides it (e.g. to match a prefix/range in a tac_plus-ng `device` block).
    """

    device = models.OneToOneField(
        to="dcim.Device",
        on_delete=models.CASCADE,
        related_name="tacacs_client",
    )
    server = models.ForeignKey(
        to=TacacsServer,
        on_delete=models.PROTECT,
        related_name="clients",
    )
    key_secret = models.ForeignKey(
        to="extras.Secret",
        on_delete=models.PROTECT,
        related_name="tacacs_clients",
        help_text="Nautobot Secret holding the TACACS+ shared key (resolved at render time).",
    )
    address = models.CharField(
        max_length=255,
        blank=True,
        help_text="Optional source address/prefix override (defaults to the Device's primary IP).",
    )
    description = models.CharField(max_length=255, blank=True)

    natural_key_field_names = ["device"]

    class Meta:
        """Meta attributes."""

        ordering = ["device"]
        verbose_name = "TACACS client"
        verbose_name_plural = "TACACS clients"

    def __str__(self):
        """Return the string representation."""
        return f"{self.device} (TACACS client)"

    @property
    def source_address(self):
        """Resolve the address used in the rendered `device` block."""
        if self.address:
            return self.address
        primary_ip = getattr(self.device, "primary_ip", None)
        if primary_ip:
            return str(primary_ip.address.ip)
        return None

    def clean(self):
        """Validate that the client has a resolvable source address."""
        super().clean()
        if not self.address and not getattr(self.device, "primary_ip", None):
            raise ValidationError("Device has no primary IP; set an explicit `address` override for this client.")


@extras_features("custom_fields", "custom_validators", "export_templates", "graphql", "relationships", "webhooks")
class TacacsRule(PrimaryModel):
    """An entry in the tac_plus-ng `ruleset` mapping group membership to a profile."""

    server = models.ForeignKey(
        to=TacacsServer,
        on_delete=models.CASCADE,
        related_name="rules",
    )
    weight = models.PositiveSmallIntegerField(
        default=100,
        help_text="Evaluation order within the ruleset (lower is evaluated first).",
    )
    match_group = models.ForeignKey(
        to=TacacsGroup,
        on_delete=models.PROTECT,
        related_name="rules",
        help_text="Rule matches users who are a member of this group.",
    )
    profile = models.ForeignKey(
        to=TacacsProfile,
        on_delete=models.PROTECT,
        related_name="rules",
        help_text="Profile granted when the rule matches.",
    )
    enabled = models.BooleanField(default=True)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        """Meta attributes."""

        ordering = ["server", "weight", "match_group"]
        verbose_name = "TACACS rule"
        verbose_name_plural = "TACACS rules"
        unique_together = [["server", "match_group", "profile"]]

    def __str__(self):
        """Return the string representation."""
        return f"[{self.weight}] {self.match_group} -> {self.profile}"

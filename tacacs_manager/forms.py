"""Forms for the TACACS Manager app (object create/edit, filter, bulk-edit)."""

from django import forms
from nautobot.apps.forms import (
    NautobotBulkEditForm,
    NautobotFilterForm,
    NautobotModelForm,
    StatusModelFilterFormMixin,
)

from tacacs_manager.models import (
    TacacsClient,
    TacacsGroup,
    TacacsProfile,
    TacacsRule,
    TacacsServer,
    TacacsUser,
)


# ---------------------------------------------------------------------------
# TacacsServer
# ---------------------------------------------------------------------------
class TacacsServerForm(NautobotModelForm):
    """Create/edit form for the TacacsServer model."""

    class Meta:
        """Meta attributes."""

        model = TacacsServer
        fields = [
            "name",
            "hostname",
            "ssh_port",
            "config_dir",
            "include_filename",
            "base_config_filename",
            "binary_path",
            "reload_command",
            "secrets_group",
            "status",
            "description",
            "tags",
        ]


class TacacsServerFilterForm(StatusModelFilterFormMixin, NautobotFilterForm):
    """Filter form for the TacacsServer model."""

    model = TacacsServer
    q = forms.CharField(required=False, label="Search")


class TacacsServerBulkEditForm(NautobotBulkEditForm):
    """Bulk-edit form for the TacacsServer model."""

    pk = forms.ModelMultipleChoiceField(queryset=TacacsServer.objects.all(), widget=forms.MultipleHiddenInput)
    ssh_port = forms.IntegerField(required=False)
    description = forms.CharField(max_length=255, required=False)

    class Meta:
        """Meta attributes."""

        nullable_fields = ["description"]


# ---------------------------------------------------------------------------
# TacacsGroup
# ---------------------------------------------------------------------------
class TacacsGroupForm(NautobotModelForm):
    """Create/edit form for the TacacsGroup model."""

    class Meta:
        """Meta attributes."""

        model = TacacsGroup
        fields = ["name", "parent", "description"]


class TacacsGroupFilterForm(NautobotFilterForm):
    """Filter form for the TacacsGroup model."""

    model = TacacsGroup
    q = forms.CharField(required=False, label="Search")


# ---------------------------------------------------------------------------
# TacacsProfile
# ---------------------------------------------------------------------------
class TacacsProfileForm(NautobotModelForm):
    """Create/edit form for the TacacsProfile model."""

    class Meta:
        """Meta attributes."""

        model = TacacsProfile
        fields = ["name", "script", "description", "tags"]
        widgets = {"script": forms.Textarea(attrs={"rows": 12, "class": "text-monospace"})}


class TacacsProfileFilterForm(NautobotFilterForm):
    """Filter form for the TacacsProfile model."""

    model = TacacsProfile
    q = forms.CharField(required=False, label="Search")


# ---------------------------------------------------------------------------
# TacacsUser
# ---------------------------------------------------------------------------
class TacacsUserForm(NautobotModelForm):
    """Create/edit form for the TacacsUser model."""

    class Meta:
        """Meta attributes."""

        model = TacacsUser
        fields = ["username", "groups", "enabled", "description", "tags"]


class TacacsUserFilterForm(NautobotFilterForm):
    """Filter form for the TacacsUser model."""

    model = TacacsUser
    q = forms.CharField(required=False, label="Search")


# ---------------------------------------------------------------------------
# TacacsClient
# ---------------------------------------------------------------------------
class TacacsClientForm(NautobotModelForm):
    """Create/edit form for the TacacsClient model."""

    class Meta:
        """Meta attributes."""

        model = TacacsClient
        fields = ["device", "server", "key_secret", "address", "description", "tags"]


class TacacsClientFilterForm(NautobotFilterForm):
    """Filter form for the TacacsClient model."""

    model = TacacsClient
    q = forms.CharField(required=False, label="Search")


# ---------------------------------------------------------------------------
# TacacsRule
# ---------------------------------------------------------------------------
class TacacsRuleForm(NautobotModelForm):
    """Create/edit form for the TacacsRule model."""

    class Meta:
        """Meta attributes."""

        model = TacacsRule
        fields = ["server", "weight", "match_group", "profile", "enabled", "description", "tags"]


class TacacsRuleFilterForm(NautobotFilterForm):
    """Filter form for the TacacsRule model."""

    model = TacacsRule
    q = forms.CharField(required=False, label="Search")

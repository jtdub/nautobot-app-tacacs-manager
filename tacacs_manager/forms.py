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
    class Meta:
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
    model = TacacsServer
    q = forms.CharField(required=False, label="Search")


class TacacsServerBulkEditForm(NautobotBulkEditForm):
    pk = forms.ModelMultipleChoiceField(queryset=TacacsServer.objects.all(), widget=forms.MultipleHiddenInput)
    ssh_port = forms.IntegerField(required=False)
    description = forms.CharField(max_length=255, required=False)

    class Meta:
        nullable_fields = ["description"]


# ---------------------------------------------------------------------------
# TacacsGroup
# ---------------------------------------------------------------------------
class TacacsGroupForm(NautobotModelForm):
    class Meta:
        model = TacacsGroup
        fields = ["name", "parent", "description"]


class TacacsGroupFilterForm(NautobotFilterForm):
    model = TacacsGroup
    q = forms.CharField(required=False, label="Search")


# ---------------------------------------------------------------------------
# TacacsProfile
# ---------------------------------------------------------------------------
class TacacsProfileForm(NautobotModelForm):
    class Meta:
        model = TacacsProfile
        fields = ["name", "script", "description", "tags"]
        widgets = {"script": forms.Textarea(attrs={"rows": 12, "class": "text-monospace"})}


class TacacsProfileFilterForm(NautobotFilterForm):
    model = TacacsProfile
    q = forms.CharField(required=False, label="Search")


# ---------------------------------------------------------------------------
# TacacsUser
# ---------------------------------------------------------------------------
class TacacsUserForm(NautobotModelForm):
    class Meta:
        model = TacacsUser
        fields = ["username", "groups", "enabled", "description", "tags"]


class TacacsUserFilterForm(NautobotFilterForm):
    model = TacacsUser
    q = forms.CharField(required=False, label="Search")


# ---------------------------------------------------------------------------
# TacacsClient
# ---------------------------------------------------------------------------
class TacacsClientForm(NautobotModelForm):
    class Meta:
        model = TacacsClient
        fields = ["device", "server", "key_secret", "address", "description", "tags"]


class TacacsClientFilterForm(NautobotFilterForm):
    model = TacacsClient
    q = forms.CharField(required=False, label="Search")


# ---------------------------------------------------------------------------
# TacacsRule
# ---------------------------------------------------------------------------
class TacacsRuleForm(NautobotModelForm):
    class Meta:
        model = TacacsRule
        fields = ["server", "weight", "match_group", "profile", "enabled", "description", "tags"]


class TacacsRuleFilterForm(NautobotFilterForm):
    model = TacacsRule
    q = forms.CharField(required=False, label="Search")

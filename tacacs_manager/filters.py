"""FilterSets for the TACACS Manager app."""

from nautobot.apps.filters import (
    BaseFilterSet,
    NaturalKeyOrPKMultipleChoiceFilter,
    NautobotFilterSet,
    SearchFilter,
    StatusModelFilterSetMixin,
)
from nautobot.dcim.models import Device
from nautobot.extras.models import SecretsGroup

from tacacs_manager.models import (
    TacacsClient,
    TacacsGroup,
    TacacsProfile,
    TacacsRule,
    TacacsServer,
    TacacsUser,
)


class TacacsServerFilterSet(StatusModelFilterSetMixin, NautobotFilterSet):
    """FilterSet for the TacacsServer model."""

    q = SearchFilter(filter_predicates={"name": "icontains", "hostname": "icontains", "description": "icontains"})
    secrets_group = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=SecretsGroup.objects.all(),
        to_field_name="name",
        label="Secrets Group (name or ID)",
    )

    class Meta:
        """Meta attributes."""

        model = TacacsServer
        fields = ["id", "name", "hostname", "ssh_port", "tags"]


class TacacsGroupFilterSet(BaseFilterSet):
    """FilterSet for the TacacsGroup model."""

    q = SearchFilter(filter_predicates={"name": "icontains", "description": "icontains"})
    parent = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=TacacsGroup.objects.all(),
        to_field_name="name",
        label="Parent group (name or ID)",
    )

    class Meta:
        """Meta attributes."""

        model = TacacsGroup
        fields = ["id", "name"]


class TacacsProfileFilterSet(NautobotFilterSet):
    """FilterSet for the TacacsProfile model."""

    q = SearchFilter(filter_predicates={"name": "icontains", "script": "icontains", "description": "icontains"})

    class Meta:
        """Meta attributes."""

        model = TacacsProfile
        fields = ["id", "name", "tags"]


class TacacsUserFilterSet(NautobotFilterSet):
    """FilterSet for the TacacsUser model."""

    q = SearchFilter(filter_predicates={"username": "icontains", "description": "icontains"})
    groups = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=TacacsGroup.objects.all(),
        to_field_name="name",
        label="Group (name or ID)",
    )

    class Meta:
        """Meta attributes."""

        model = TacacsUser
        fields = ["id", "username", "enabled", "tags"]


class TacacsClientFilterSet(NautobotFilterSet):
    """FilterSet for the TacacsClient model."""

    q = SearchFilter(filter_predicates={"address": "icontains", "description": "icontains"})
    device = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=Device.objects.all(),
        to_field_name="name",
        label="Device (name or ID)",
    )
    server = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=TacacsServer.objects.all(),
        to_field_name="name",
        label="Server (name or ID)",
    )

    class Meta:
        """Meta attributes."""

        model = TacacsClient
        fields = ["id", "address", "tags"]


class TacacsRuleFilterSet(NautobotFilterSet):
    """FilterSet for the TacacsRule model."""

    q = SearchFilter(filter_predicates={"description": "icontains"})
    server = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=TacacsServer.objects.all(),
        to_field_name="name",
        label="Server (name or ID)",
    )
    match_group = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=TacacsGroup.objects.all(),
        to_field_name="name",
        label="Match group (name or ID)",
    )
    profile = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=TacacsProfile.objects.all(),
        to_field_name="name",
        label="Profile (name or ID)",
    )

    class Meta:
        """Meta attributes."""

        model = TacacsRule
        fields = ["id", "weight", "enabled", "tags"]

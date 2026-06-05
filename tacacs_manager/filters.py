"""FilterSets for the TACACS Manager app."""

from nautobot.apps.filters import BaseFilterSet, NaturalKeyOrPKMultipleChoiceFilter, SearchFilter, StatusModelFilterSetMixin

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


class TacacsServerFilterSet(StatusModelFilterSetMixin, BaseFilterSet):
    q = SearchFilter(filter_predicates={"name": "icontains", "hostname": "icontains", "description": "icontains"})
    secrets_group = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=SecretsGroup.objects.all(),
        to_field_name="name",
        label="Secrets Group (name or ID)",
    )

    class Meta:
        model = TacacsServer
        fields = ["id", "name", "hostname", "ssh_port"]


class TacacsGroupFilterSet(BaseFilterSet):
    q = SearchFilter(filter_predicates={"name": "icontains", "description": "icontains"})
    parent = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=TacacsGroup.objects.all(),
        to_field_name="name",
        label="Parent group (name or ID)",
    )

    class Meta:
        model = TacacsGroup
        fields = ["id", "name"]


class TacacsProfileFilterSet(BaseFilterSet):
    q = SearchFilter(filter_predicates={"name": "icontains", "script": "icontains", "description": "icontains"})

    class Meta:
        model = TacacsProfile
        fields = ["id", "name"]


class TacacsUserFilterSet(BaseFilterSet):
    q = SearchFilter(filter_predicates={"username": "icontains", "description": "icontains"})
    groups = NaturalKeyOrPKMultipleChoiceFilter(
        queryset=TacacsGroup.objects.all(),
        to_field_name="name",
        label="Group (name or ID)",
    )

    class Meta:
        model = TacacsUser
        fields = ["id", "username", "enabled"]


class TacacsClientFilterSet(BaseFilterSet):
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
        model = TacacsClient
        fields = ["id", "address"]


class TacacsRuleFilterSet(BaseFilterSet):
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
        model = TacacsRule
        fields = ["id", "weight", "enabled"]

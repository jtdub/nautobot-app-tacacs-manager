"""UI viewsets for the TACACS Manager app.

Detail views use the Nautobot 3.0 UI Component Framework (`object_detail_content`)
rather than per-model Django templates.
"""

from nautobot.apps.ui import ObjectDetailContent, ObjectFieldsPanel, SectionChoices
from nautobot.apps.views import NautobotUIViewSet

from tacacs_manager import filters, forms, models, tables
from tacacs_manager.api import serializers


class TacacsServerUIViewSet(NautobotUIViewSet):
    """UI viewset for the TacacsServer model."""

    queryset = models.TacacsServer.objects.all()
    table_class = tables.TacacsServerTable
    form_class = forms.TacacsServerForm
    filterset_class = filters.TacacsServerFilterSet
    filterset_form_class = forms.TacacsServerFilterForm
    bulk_update_form_class = forms.TacacsServerBulkEditForm
    serializer_class = serializers.TacacsServerSerializer

    object_detail_content = ObjectDetailContent(
        panels=[
            ObjectFieldsPanel(
                weight=100,
                section=SectionChoices.LEFT_HALF,
                fields=[
                    "name",
                    "hostname",
                    "ssh_port",
                    "status",
                    "secrets_group",
                    "description",
                ],
            ),
            ObjectFieldsPanel(
                weight=100,
                section=SectionChoices.RIGHT_HALF,
                fields=["config_dir", "include_filename", "base_config_filename", "binary_path", "reload_command"],
            ),
        ]
    )


class TacacsGroupUIViewSet(NautobotUIViewSet):
    """UI viewset for the TacacsGroup model."""

    queryset = models.TacacsGroup.objects.all()
    table_class = tables.TacacsGroupTable
    form_class = forms.TacacsGroupForm
    filterset_class = filters.TacacsGroupFilterSet
    filterset_form_class = forms.TacacsGroupFilterForm
    serializer_class = serializers.TacacsGroupSerializer

    object_detail_content = ObjectDetailContent(
        panels=[ObjectFieldsPanel(weight=100, section=SectionChoices.FULL_WIDTH, fields="__all__")]
    )


class TacacsProfileUIViewSet(NautobotUIViewSet):
    """UI viewset for the TacacsProfile model."""

    queryset = models.TacacsProfile.objects.all()
    table_class = tables.TacacsProfileTable
    form_class = forms.TacacsProfileForm
    filterset_class = filters.TacacsProfileFilterSet
    filterset_form_class = forms.TacacsProfileFilterForm
    serializer_class = serializers.TacacsProfileSerializer

    object_detail_content = ObjectDetailContent(
        panels=[
            ObjectFieldsPanel(weight=100, section=SectionChoices.FULL_WIDTH, fields=["name", "description", "script"])
        ]
    )


class TacacsUserUIViewSet(NautobotUIViewSet):
    """UI viewset for the TacacsUser model."""

    queryset = models.TacacsUser.objects.all().prefetch_related("groups")
    table_class = tables.TacacsUserTable
    form_class = forms.TacacsUserForm
    filterset_class = filters.TacacsUserFilterSet
    filterset_form_class = forms.TacacsUserFilterForm
    serializer_class = serializers.TacacsUserSerializer

    object_detail_content = ObjectDetailContent(
        panels=[
            ObjectFieldsPanel(
                weight=100,
                section=SectionChoices.FULL_WIDTH,
                fields=["username", "enabled", "groups", "description"],
            )
        ]
    )


class TacacsClientUIViewSet(NautobotUIViewSet):
    """UI viewset for the TacacsClient model."""

    queryset = models.TacacsClient.objects.select_related("device", "server", "key_secret").all()
    table_class = tables.TacacsClientTable
    form_class = forms.TacacsClientForm
    filterset_class = filters.TacacsClientFilterSet
    filterset_form_class = forms.TacacsClientFilterForm
    serializer_class = serializers.TacacsClientSerializer

    object_detail_content = ObjectDetailContent(
        panels=[
            ObjectFieldsPanel(
                weight=100,
                section=SectionChoices.FULL_WIDTH,
                fields=["device", "server", "address", "key_secret", "description"],
            )
        ]
    )


class TacacsRuleUIViewSet(NautobotUIViewSet):
    """UI viewset for the TacacsRule model."""

    queryset = models.TacacsRule.objects.select_related("server", "match_group", "profile").all()
    table_class = tables.TacacsRuleTable
    form_class = forms.TacacsRuleForm
    filterset_class = filters.TacacsRuleFilterSet
    filterset_form_class = forms.TacacsRuleFilterForm
    serializer_class = serializers.TacacsRuleSerializer

    object_detail_content = ObjectDetailContent(
        panels=[
            ObjectFieldsPanel(
                weight=100,
                section=SectionChoices.FULL_WIDTH,
                fields=["server", "weight", "match_group", "profile", "enabled", "description"],
            )
        ]
    )

"""REST API views for the TACACS Manager app."""

from nautobot.apps.api import NautobotModelViewSet

from tacacs_manager import filters, models
from tacacs_manager.api import serializers


class TacacsServerViewSet(NautobotModelViewSet):
    queryset = models.TacacsServer.objects.all()
    serializer_class = serializers.TacacsServerSerializer
    filterset_class = filters.TacacsServerFilterSet


class TacacsGroupViewSet(NautobotModelViewSet):
    queryset = models.TacacsGroup.objects.all()
    serializer_class = serializers.TacacsGroupSerializer
    filterset_class = filters.TacacsGroupFilterSet


class TacacsProfileViewSet(NautobotModelViewSet):
    queryset = models.TacacsProfile.objects.all()
    serializer_class = serializers.TacacsProfileSerializer
    filterset_class = filters.TacacsProfileFilterSet


class TacacsUserViewSet(NautobotModelViewSet):
    queryset = models.TacacsUser.objects.all().prefetch_related("groups")
    serializer_class = serializers.TacacsUserSerializer
    filterset_class = filters.TacacsUserFilterSet


class TacacsClientViewSet(NautobotModelViewSet):
    queryset = models.TacacsClient.objects.select_related("device", "server", "key_secret").all()
    serializer_class = serializers.TacacsClientSerializer
    filterset_class = filters.TacacsClientFilterSet


class TacacsRuleViewSet(NautobotModelViewSet):
    queryset = models.TacacsRule.objects.select_related("server", "match_group", "profile").all()
    serializer_class = serializers.TacacsRuleSerializer
    filterset_class = filters.TacacsRuleFilterSet

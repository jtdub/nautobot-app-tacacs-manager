"""REST API serializers for the TACACS Manager app."""

from nautobot.apps.api import NautobotModelSerializer, TaggedModelSerializerMixin

from tacacs_manager.models import (
    TacacsClient,
    TacacsGroup,
    TacacsProfile,
    TacacsRule,
    TacacsServer,
    TacacsUser,
)


class TacacsServerSerializer(NautobotModelSerializer, TaggedModelSerializerMixin):
    class Meta:
        model = TacacsServer
        fields = "__all__"


class TacacsGroupSerializer(NautobotModelSerializer):
    class Meta:
        model = TacacsGroup
        fields = "__all__"


class TacacsProfileSerializer(NautobotModelSerializer, TaggedModelSerializerMixin):
    class Meta:
        model = TacacsProfile
        fields = "__all__"


class TacacsUserSerializer(NautobotModelSerializer, TaggedModelSerializerMixin):
    class Meta:
        model = TacacsUser
        # NOTE (Nautobot 3.0): m2m fields are excluded from the REST response by
        # default. `groups` is returned when the request passes `?exclude_m2m=false`.
        fields = "__all__"


class TacacsClientSerializer(NautobotModelSerializer, TaggedModelSerializerMixin):
    class Meta:
        model = TacacsClient
        fields = "__all__"


class TacacsRuleSerializer(NautobotModelSerializer, TaggedModelSerializerMixin):
    class Meta:
        model = TacacsRule
        fields = "__all__"

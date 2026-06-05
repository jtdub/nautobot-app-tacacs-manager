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
    """Serializer for the TacacsServer model."""

    class Meta:
        """Meta attributes."""

        model = TacacsServer
        fields = "__all__"


class TacacsGroupSerializer(NautobotModelSerializer):
    """Serializer for the TacacsGroup model."""

    class Meta:
        """Meta attributes."""

        model = TacacsGroup
        fields = "__all__"


class TacacsProfileSerializer(NautobotModelSerializer, TaggedModelSerializerMixin):
    """Serializer for the TacacsProfile model."""

    class Meta:
        """Meta attributes."""

        model = TacacsProfile
        fields = "__all__"


class TacacsUserSerializer(NautobotModelSerializer, TaggedModelSerializerMixin):
    """Serializer for the TacacsUser model."""

    class Meta:
        """Meta attributes."""

        model = TacacsUser
        # NOTE (Nautobot 3.0): m2m fields are excluded from the REST response by
        # default. `groups` is returned when the request passes `?exclude_m2m=false`.
        fields = "__all__"


class TacacsClientSerializer(NautobotModelSerializer, TaggedModelSerializerMixin):
    """Serializer for the TacacsClient model."""

    class Meta:
        """Meta attributes."""

        model = TacacsClient
        fields = "__all__"


class TacacsRuleSerializer(NautobotModelSerializer, TaggedModelSerializerMixin):
    """Serializer for the TacacsRule model."""

    class Meta:
        """Meta attributes."""

        model = TacacsRule
        fields = "__all__"

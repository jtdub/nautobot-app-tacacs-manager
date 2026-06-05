"""Tables for the TACACS Manager list views."""

import django_tables2 as tables

from nautobot.apps.tables import BaseTable, ButtonsColumn, StatusTableMixin, ToggleColumn

from tacacs_manager.models import (
    TacacsClient,
    TacacsGroup,
    TacacsProfile,
    TacacsRule,
    TacacsServer,
    TacacsUser,
)


class TacacsServerTable(StatusTableMixin, BaseTable):
    pk = ToggleColumn()
    name = tables.LinkColumn()
    actions = ButtonsColumn(TacacsServer)

    class Meta(BaseTable.Meta):
        model = TacacsServer
        fields = ["pk", "name", "hostname", "ssh_port", "secrets_group", "status", "description"]
        default_columns = ["pk", "name", "hostname", "ssh_port", "status"]


class TacacsGroupTable(BaseTable):
    pk = ToggleColumn()
    name = tables.LinkColumn()
    actions = ButtonsColumn(TacacsGroup)

    class Meta(BaseTable.Meta):
        model = TacacsGroup
        fields = ["pk", "name", "parent", "description"]
        default_columns = ["pk", "name", "parent", "description"]


class TacacsProfileTable(BaseTable):
    pk = ToggleColumn()
    name = tables.LinkColumn()
    actions = ButtonsColumn(TacacsProfile)

    class Meta(BaseTable.Meta):
        model = TacacsProfile
        fields = ["pk", "name", "description"]
        default_columns = ["pk", "name", "description"]


class TacacsUserTable(BaseTable):
    pk = ToggleColumn()
    username = tables.LinkColumn()
    group_count = tables.Column(accessor="groups.count", verbose_name="Groups", orderable=False)
    actions = ButtonsColumn(TacacsUser)

    class Meta(BaseTable.Meta):
        model = TacacsUser
        fields = ["pk", "username", "group_count", "enabled", "description"]
        default_columns = ["pk", "username", "group_count", "enabled"]


class TacacsClientTable(BaseTable):
    pk = ToggleColumn()
    device = tables.LinkColumn()
    actions = ButtonsColumn(TacacsClient)

    class Meta(BaseTable.Meta):
        model = TacacsClient
        fields = ["pk", "device", "server", "key_secret", "address", "description"]
        default_columns = ["pk", "device", "server", "address"]


class TacacsRuleTable(BaseTable):
    pk = ToggleColumn()
    pk_link = tables.LinkColumn(viewname="plugins:tacacs_manager:tacacsrule", args=[tables.A("pk")], text="Rule")
    actions = ButtonsColumn(TacacsRule)

    class Meta(BaseTable.Meta):
        model = TacacsRule
        fields = ["pk", "pk_link", "server", "weight", "match_group", "profile", "enabled", "description"]
        default_columns = ["pk", "pk_link", "server", "weight", "match_group", "profile", "enabled"]

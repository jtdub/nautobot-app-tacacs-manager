"""Model-level tests (validation, helpers, rendering integration)."""

from unittest import mock

from django.core.exceptions import ValidationError
from nautobot.apps.testing import TestCase

from tacacs_manager.models import TacacsGroup, TacacsRule
from tacacs_manager.rendering import render_aaa_cfg
from tacacs_manager.tests import fixtures


class TacacsGroupTest(TestCase):
    """Tests for the TacacsGroup model."""

    def test_group_cannot_be_its_own_parent(self):
        group = fixtures.make_group("admin")
        group.parent = group
        with self.assertRaises(ValidationError):
            group.full_clean()

    def test_nested_membership_renders(self):
        admin = fixtures.make_group("admin")
        TacacsGroup.objects.create(name="ops", parent=admin)
        self.assertEqual(TacacsGroup.objects.get(name="ops").parent, admin)


class TacacsClientTest(TestCase):
    """Tests for the TacacsClient model."""

    def test_source_address_defaults_to_primary_ip(self):
        client = fixtures.make_client()
        self.assertEqual(client.source_address, "10.1.1.1")

    def test_address_override_wins(self):
        client = fixtures.make_client()
        client.address = "10.9.9.0/24"
        self.assertEqual(client.source_address, "10.9.9.0/24")


class RenderIntegrationTest(TestCase):
    """Integration tests for full AAA config rendering."""

    def test_render_full_config(self):
        server = fixtures.make_server()
        device = fixtures.make_device("rtr1")
        fixtures.make_client(server=server, device=device)
        admin = fixtures.make_group("admin")
        profile = fixtures.make_profile("netadmin")
        fixtures.make_user("cisco", groups=[admin])
        TacacsRule.objects.create(server=server, match_group=admin, profile=profile)

        # The client's key Secret resolves from the TACACS_KEY env var (see fixtures.make_client).
        with mock.patch.dict("os.environ", {"TACACS_KEY": "s3cr3t"}):
            out = render_aaa_cfg(server)
        self.assertIn("device rtr1 {", out)
        self.assertIn("address = 10.1.1.1", out)
        self.assertIn("profile netadmin {", out)
        self.assertIn("user cisco {", out)
        self.assertIn("if (member == admin) {", out)

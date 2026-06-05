"""Tests for the tac_plus-ng config rendering.

`TestTemplateRendering` is a *standalone* test (no database/Nautobot import) exercising the
Jinja template via plain objects. `TestRenderAaaCfg` runs under the Nautobot test runner and
exercises `build_context`/`render_aaa_cfg` against real ORM objects.
"""

from types import SimpleNamespace

from django.test import SimpleTestCase

from tacacs_manager.rendering import mask_secrets, render_from_context


def _groups_holder(items):
    return SimpleNamespace(all=lambda: items)


class TestTemplateRendering(SimpleTestCase):
    """Template-level tests that need no database."""

    def _context(self):
        admin = SimpleNamespace(name="admin", parent=None)
        ops = SimpleNamespace(name="ops", parent=admin)
        netadmin = SimpleNamespace(name="netadmin", script="if (service == shell) {\n    permit\n}")
        return {
            "server": SimpleNamespace(name="tac1", hostname="10.0.0.5"),
            "clients": [
                {"name": "rtr1", "address": "10.1.1.1", "key": "s3cr3t"},
                {"name": "sw1", "address": "10.1.1.2", "key": "k3y2"},
            ],
            "profiles": [netadmin],
            "groups": [admin, ops],
            "users": [
                SimpleNamespace(username="cisco", groups=_groups_holder([admin])),
                SimpleNamespace(username="oper", groups=_groups_holder([ops])),
            ],
            "rules": [
                SimpleNamespace(match_group=admin, profile=netadmin),
                SimpleNamespace(match_group=ops, profile=netadmin),
            ],
        }

    def test_renders_expected_blocks(self):
        out = render_from_context(self._context())
        self.assertIn("device rtr1 {", out)
        self.assertIn("address = 10.1.1.1", out)
        self.assertIn("key = s3cr3t", out)
        self.assertIn("profile netadmin {", out)
        self.assertIn("group ops {", out)
        self.assertIn("member = admin", out)  # ops inherits admin
        self.assertIn("user cisco {", out)
        self.assertIn("ruleset {", out)
        self.assertIn("if (member == admin) {", out)
        self.assertIn("profile = netadmin", out)

    def test_profile_script_is_indented(self):
        out = render_from_context(self._context())
        # The script body is indented 8 spaces inside `script { ... }`.
        self.assertIn("        if (service == shell) {", out)

    def test_mask_secrets_redacts_keys_only(self):
        out = render_from_context(self._context())
        masked = mask_secrets(out)
        self.assertNotIn("s3cr3t", masked)
        self.assertNotIn("k3y2", masked)
        self.assertIn("key = **********", masked)
        # Non-secret content is preserved.
        self.assertIn("address = 10.1.1.1", masked)
        self.assertIn("user cisco {", masked)

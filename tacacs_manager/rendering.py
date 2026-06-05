"""Pure-Python rendering of tac_plus-ng AAA config from the data models.

Kept free of any SSH/IO so it can be unit-tested against golden output and so the
deploy Job and the UI can both reuse it. The output is the `aaa.cfg` *include* — the
server's static base config (`spawnd`, MAVIS/PAM backend, logging) must `include` it.
"""

import re

from jinja2 import Environment, PackageLoader, StrictUndefined

# Matches a `key = <value>` line so shared secrets can be masked in diff previews.
_KEY_LINE_RE = re.compile(r"(?im)^(\s*key\s*=\s*).+$")

MASK = "**********"


def _environment():
    return Environment(
        loader=PackageLoader("tacacs_manager", "jinja_templates"),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
        autoescape=False,  # noqa: S701 - device config output, not HTML; escaping would corrupt it
        undefined=StrictUndefined,
    )


def build_context(server, *, reveal_keys=True):
    """Assemble the template context for a server.

    Clients and rules are scoped to the server; groups, profiles, and users are global
    (shared across servers). Shared keys are resolved from each client's Nautobot Secret
    unless ``reveal_keys`` is False (used when keys must not be materialized).
    """
    # Imported lazily so this module (and render_from_context) is importable without Django.
    from tacacs_manager.models import TacacsGroup, TacacsProfile, TacacsUser  # pylint: disable=import-outside-toplevel

    clients = []
    for client in server.clients.select_related("device", "key_secret").all():
        key = MASK
        if reveal_keys:
            key = client.key_secret.get_value(obj=client.device)
        clients.append(
            {
                "name": client.device.name,
                "address": client.source_address,
                "key": key,
            }
        )

    rules = (
        server.rules.filter(enabled=True)
        .select_related("match_group", "profile")
        .order_by("weight", "match_group__name")
    )

    return {
        "server": server,
        "clients": clients,
        "profiles": list(TacacsProfile.objects.all().order_by("name")),
        "groups": list(TacacsGroup.objects.select_related("parent").order_by("name")),
        "users": list(TacacsUser.objects.filter(enabled=True).prefetch_related("groups").order_by("username")),
        "rules": list(rules),
    }


def render_from_context(context):
    """Render the template from an already-built context dict.

    Separated from :func:`build_context` so the template can be unit-tested with plain
    objects (no database/ORM required).
    """
    template = _environment().get_template("aaa.cfg.j2")
    return template.render(**context)


def render_aaa_cfg(server, *, reveal_keys=True):
    """Render the full `aaa.cfg` include for ``server`` and return it as a string."""
    return render_from_context(build_context(server, reveal_keys=reveal_keys))


def mask_secrets(text):
    """Redact `key = ...` values so secrets never land in JobResult/diff logs."""
    return _KEY_LINE_RE.sub(rf"\g<1>{MASK}", text)

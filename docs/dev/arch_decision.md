# Architecture Decision Records

The intention is to document deviations from a standard Model View Controller (MVC) design, and
the key architectural decisions behind this App.

## ADR-1: Full data model as the source of truth

TACACS clients, users, groups, profiles, and rules are first-class Nautobot models (not Jinja
templates or raw config blobs). The config is *rendered from the database*, giving UI/REST/
GraphQL, change logging, and validation for free.

## ADR-2: External authentication; authorization-only users

The tac_plus-ng server authenticates users externally (local Linux accounts via MAVIS→PAM), so
the App **never stores passwords**. `TacacsUser` models only authorization data (group
membership), which the ruleset maps to a profile.

## ADR-3: Clients reuse `dcim.Device`

A `TacacsClient` is a `OneToOneField` extension of an existing `dcim.Device`. This ties AAA
config to real inventory and lets the client's source address derive from the device's primary
IP. A template extension surfaces the client config on the Device detail page.

## ADR-4: Secrets for shared keys and SSH credentials

Per-client TACACS shared keys reference a Nautobot **Secret** (resolved at render time), and SSH
credentials come from a **Secrets Group**. No secrets are stored in App models, and `key = ...`
values are masked in diffs and logs.

## ADR-5: Plain Paramiko/SCP, not Nornir/netmiko

The deploy target is a single Linux host, so the Job uses plain Paramiko/SCP rather than
netmiko/Nornir (which are oriented at network devices) or a dependency on the Golden Config app
(Git/Nornir/GraphQL-centric). The render→diff patterns are mirrored, not imported.

## ADR-6: In-context syntax validation

The rendered `aaa.cfg` is a *fragment* that only parses inside the `id = tac_plus-ng { ... }`
block, so it cannot be validated standalone. The Job validates by repointing the base config's
`include` at the candidate file and running `tac_plus-ng -P` against the base config — checking
the new include **in context** before it goes live.

## ADR-7: AAA-only scope

The App owns only the AAA include (`aaa.cfg`). Global blocks (`spawnd`, the MAVIS/PAM backend,
logging) are operator-provisioned in the base config, which must `include` the managed file.

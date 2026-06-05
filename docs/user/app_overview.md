# App Overview

This document provides an overview of the App including critical information and important considerations when applying it to your Nautobot environment.

!!! note
    Throughout this documentation, the terms "app" and "plugin" will be used interchangeably.

## Description

Tacacs Manager makes Nautobot the source of truth for [tac_plus-ng](https://github.com/MarcJHuber/event-driven-servers) TACACS+ AAA configuration and deploys it to the server over SSH. It models the AAA objects natively (UI / REST / GraphQL), renders them into a tac_plus-ng `aaa.cfg` include, and provides a Nautobot Job that validates and reloads the configuration safely.

### Data model

| Model | Purpose |
|---|---|
| `TacacsServer` | The Linux host running tac_plus-ng (SSH/connection + file-layout settings). |
| `TacacsClient` | A NAS client; 1:1 with `dcim.Device`. Shared key referenced from a Nautobot **Secret**. |
| `TacacsGroup` | A `group` template (supports a parent for nested membership). |
| `TacacsUser` | A `user` for authorization only — group membership, **no password**. |
| `TacacsProfile` | A `profile` authorization script. |
| `TacacsRule` | An ordered `ruleset` entry mapping group membership → profile. |

Groups, profiles, and users are global; clients and rules are scoped to a server.

## Audience (User Personas) - Who should use this App?

Network and security engineers who run a tac_plus-ng TACACS+ server for device administration
and want their AAA configuration (which devices are clients, which users get which privileges)
managed as structured data in Nautobot alongside their inventory, rather than hand-edited on
the server.

## Authors and Maintainers

- James Williams

## Nautobot Features Used

- **Models / UI / REST / GraphQL** for the six TACACS objects.
- **Jobs** — the "Deploy tac_plus-ng configuration" Job (SSH render → validate → reload).
- **Secrets & Secrets Groups** — SSH credentials and per-client shared keys (never stored in
  app models).
- **`dcim.Device` extension** — Clients are a 1:1 extension of existing devices, with a TACACS
  panel added to the Device detail page.
- **Statuses, Tags, Custom Fields, Relationships, Webhooks, Change Logging** via Nautobot's
  standard model features.

### Extras

- **Jobs**: `Deploy tac_plus-ng configuration`.
- **Template extension**: a "TACACS" panel on the `dcim.Device` detail view.
- No custom fields are created automatically by this app.

# Getting Started with the App

This document provides a step-by-step tutorial on how to get the App going and how to use it.

## Install the App

To install the App, please follow the instructions detailed in the [Installation Guide](../admin/install.md).

## First steps with the App

1. **Provision the server's base config.** Ensure tac_plus-ng is installed and its static base
   config `include`s the AAA file this app manages (default `/etc/tac_plus-ng/aaa.cfg`). See
   [External Interactions](external_interactions.md) for the required `base.cfg` contract and a
   PAM-based example.

2. **Create a Secrets Group** (Secrets → Secrets Groups) providing the SSH **username** and
   **private key** (or password) for the server, with access type *SSH*.

3. **Create a TacacsServer** (Apps → TACACS Manager → Servers) referencing that Secrets Group
   and the server's hostname, config directory, include filename, and reload command.

4. **Define your AAA objects:**
    - **Profiles** — the authorization scripts (e.g. a `netadmin` profile granting priv-lvl 15).
    - **Groups** — membership templates referenced by rules.
    - **Users** — usernames + their group membership (no passwords).
    - **Clients** — pick a `dcim.Device` and a Secret holding its TACACS shared key.
    - **Rules** — map a group to a profile, ordered by weight.

5. **Deploy.** Run the **"Deploy tac_plus-ng configuration"** Job (Jobs → Jobs). Select the
   server and run it as a **dry-run** first — it renders the config, shows a secret-masked diff,
   and runs the `tac_plus-ng -P` syntax check **without changing anything**. When you're happy,
   run it for real to swap the include in and SIGHUP-reload the daemon.

## What are the next steps?

- Gate the deploy behind approval — see [Use Cases](app_use_cases.md).
- Wire webhooks on the TACACS models to trigger an automatic deploy on change.

You can check out the [Use Cases](app_use_cases.md) section for more examples.

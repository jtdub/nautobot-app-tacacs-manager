# Tacacs Manager

<!--
Developer Note - Remove Me!

The README will have certain links/images broken until the PR is merged into `develop`. Update the GitHub links with whichever branch you're using (main etc.) if different.

The logo of the project is a placeholder (docs/images/icon-tacacs-manager.png) - please replace it with your app icon, making sure it's at least 200x200px and has a transparent background!

To avoid extra work and temporary links, make sure that publishing docs (or merging a PR) is done at the same time as setting up the docs site on RTD, then test everything.
-->

<p align="center">
  <img src="https://raw.githubusercontent.com/jtdub/nautobot-app-tacacs-manager/develop/docs/images/icon-tacacs-manager.png" class="logo" height="200px">
  <br>
  <a href="https://github.com/jtdub/nautobot-app-tacacs-manager/actions"><img src="https://github.com/jtdub/nautobot-app-tacacs-manager/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://docs.nautobot.com/projects/tacacs-manager/en/latest/"><img src="https://readthedocs.org/projects/nautobot-app-tacacs-manager/badge/"></a>
  <a href="https://pypi.org/project/tacacs-manager/"><img src="https://img.shields.io/pypi/v/tacacs-manager"></a>
  <a href="https://pypi.org/project/tacacs-manager/"><img src="https://img.shields.io/pypi/dm/tacacs-manager"></a>
  <br>
  An <a href="https://networktocode.com/nautobot-apps/">App</a> for <a href="https://nautobot.com/">Nautobot</a>.
</p>

## Overview

Tacacs Manager makes Nautobot the **source of truth for [tac_plus-ng](https://github.com/MarcJHuber/event-driven-servers) TACACS+ AAA configuration** and **deploys that configuration to the server** over SSH. Today, tac_plus-ng config is typically hand-edited on the box — error-prone, untracked, and disconnected from the device inventory that already lives in Nautobot. This app models the AAA objects natively (with UI, REST, and GraphQL), renders them into a tac_plus-ng config include, and ships a Nautobot Job that validates and reloads the configuration safely.

The app models six objects: **Servers**, **Clients**, **Users**, **Groups**, **Profiles**, and **Rules**. A TACACS Client is a 1:1 extension of an existing `dcim.Device`, so AAA config is tied to your real inventory and a client's source address is derived from the device's primary IP. Authentication is handled externally by the server (local Linux accounts via MAVIS→PAM), so **no passwords are stored in Nautobot** — users are modeled only for *authorization* (group membership → profile via the ruleset). Per-client shared keys and SSH credentials live in **Nautobot Secrets**, never in app models.

Deployment runs as the **"Deploy tac_plus-ng configuration"** Job: it renders the `aaa.cfg` include from the models, copies it to the server with Paramiko/SCP, validates it *in the context of the base config* with `tac_plus-ng -P`, swaps it in, sends **SIGHUP** to reload, and verifies the daemon. It supports a **dry-run** (render + syntax-check only) and logs a **secret-masked diff** before applying. The app manages only the AAA include; the static base config (`spawnd`, the MAVIS/PAM backend, logging) is operator-provisioned and must `include` the rendered file — see [External Interactions](docs/user/external_interactions.md).

### Screenshots

> Developer Note: Add any representative screenshots of the App in action. These images should also be added to the `docs/user/app_use_cases.md` section.

> Developer Note: Place the files in the `docs/images/` folder and link them using only full URLs from GitHub, for example: `![Overview](https://raw.githubusercontent.com/jtdub/nautobot-app-tacacs-manager/develop/docs/images/app-overview.png)`. This absolute static linking is required to ensure the README renders properly in GitHub, the docs site, and any other external sites like PyPI.

More screenshots can be found in the [Using the App](https://docs.nautobot.com/projects/tacacs-manager/en/latest/user/app_use_cases/) page in the documentation. Here's a quick overview of some of the app's added functionality:

![](https://raw.githubusercontent.com/jtdub/nautobot-app-tacacs-manager/develop/docs/images/placeholder.png)

## Try it out!

> Developer Note: Only keep this section if appropriate. Update link to correct sandbox.

This App is installed in the Nautobot Community Sandbox found over at [demo.nautobot.com](https://demo.nautobot.com/)!

> For a full list of all the available always-on sandbox environments, head over to the main page on [networktocode.com](https://www.networktocode.com/nautobot/sandbox-environments/).

## Documentation

Full documentation for this App can be found over on the [Nautobot Docs](https://docs.nautobot.com) website:

- [User Guide](https://docs.nautobot.com/projects/tacacs-manager/en/latest/user/app_overview/) - Overview, Using the App, Getting Started.
- [Administrator Guide](https://docs.nautobot.com/projects/tacacs-manager/en/latest/admin/install/) - How to Install, Configure, Upgrade, or Uninstall the App.
- [Developer Guide](https://docs.nautobot.com/projects/tacacs-manager/en/latest/dev/contributing/) - Extending the App, Code Reference, Contribution Guide.
- [Release Notes / Changelog](https://docs.nautobot.com/projects/tacacs-manager/en/latest/admin/release_notes/).
- [Frequently Asked Questions](https://docs.nautobot.com/projects/tacacs-manager/en/latest/user/faq/).

### Contributing to the Documentation

You can find all the Markdown source for the App documentation under the [`docs`](https://github.com/jtdub/nautobot-app-tacacs-manager/tree/develop/docs) folder in this repository. For simple edits, a Markdown capable editor is sufficient: clone the repository and edit away.

If you need to view the fully-generated documentation site, you can build it with [MkDocs](https://www.mkdocs.org/). A container hosting the documentation can be started using the `invoke` commands (details in the [Development Environment Guide](https://docs.nautobot.com/projects/tacacs-manager/en/latest/dev/dev_environment/#docker-development-environment)) on [http://localhost:8001](http://localhost:8001). Using this container, as your changes to the documentation are saved, they will be automatically rebuilt and any pages currently being viewed will be reloaded in your browser.

Any PRs with fixes or improvements are very welcome!

## Questions

For any questions or comments, please check the [FAQ](https://docs.nautobot.com/projects/tacacs-manager/en/latest/user/faq/) first. Feel free to also swing by the [Network to Code Slack](https://networktocode.slack.com/) (channel `#nautobot`), sign up [here](http://slack.networktocode.com/) if you don't have an account.

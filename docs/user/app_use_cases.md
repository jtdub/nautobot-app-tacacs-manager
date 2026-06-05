# Using the App

This document describes common use-cases and scenarios for this App.

## General Usage

Model your TACACS+ AAA configuration as data in Nautobot (Servers, Clients, Users, Groups,
Profiles, Rules), then run the deploy Job to render and push it to the tac_plus-ng server.
See [Getting Started](app_getting_started.md) for the end-to-end setup.

## Use-cases and common workflows

### Safe, reviewable config deploys

Run the **"Deploy tac_plus-ng configuration"** Job as a **dry-run** to render the config, view a
secret-masked diff, and run the `tac_plus-ng -P` syntax check — all without touching the server.
A real run backs up the current include, swaps in the new one, SIGHUP-reloads, and verifies the
daemon, restoring the backup automatically if the reload/verify fails.

### Requiring approval before a deploy (Nautobot 3.0)

Nautobot 3.0 removed the per-Job `approval_required` attribute in favor of **Approval
Workflows**. To require approval for deploys, an operator creates an **Approval Workflow
Definition** (*Admin → Approvals → Workflow Definitions → Add*) targeting `extras | scheduled
job` with a constraint such as:

```json
{ "job_model__name": "Deploy tac_plus-ng configuration" }
```

Matching scheduled runs then require approval before execution. Approvers need the
`extras.change_approvalworkflowstage` and `extras.view_approvalworkflowstage` permissions.

### Tying AAA to inventory

Because a `TacacsClient` is a 1:1 extension of a `dcim.Device`, each device's TACACS client
configuration (server, source address, shared-key Secret) appears in a **TACACS panel on the
Device detail page**, keeping AAA config and inventory in one place.

## Screenshots

_Add representative screenshots of the Servers/Clients list and detail views and a deploy
JobResult here._

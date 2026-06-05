# External Interactions

This document describes external dependencies and prerequisites for this App to operate.

## External System Integrations

### From the App to the tac_plus-ng server

The deploy Job connects from the Nautobot worker to the tac_plus-ng Linux host over **SSH**
(plain Paramiko/SCP — the target is a Linux server, not a network device). It:

1. Reads the current AAA include (for the diff).
2. Uploads a rendered candidate include.
3. Builds a validation config by repointing the base config's `include` at the candidate and
   runs `tac_plus-ng -P` (an **in-context** syntax check).
4. On a real run: backs up the current include, swaps in the candidate, runs the reload
   command (**SIGHUP**, e.g. `systemctl reload tac_plus-ng`), and verifies the daemon —
   restoring the backup on failure.

SSH credentials (username + private key, or password) are resolved at runtime from a Nautobot
**Secrets Group** referenced by the `TacacsServer`. Unknown SSH host keys are **rejected**
(`RejectPolicy`); pre-load the server's host key into the worker's `known_hosts`.

### Server-side contract (`base.cfg`)

The app manages **only** the AAA include (default `aaa.cfg`). The static base config must be
provisioned on the server and must `include` the AAA file from inside its
`id = tac_plus-ng { ... }` block. The `TacacsServer.base_config_filename` setting points the
in-context syntax check at this file.

```
#!/usr/local/sbin/tac_plus-ng
id = spawnd {
    listen = { port = 49 }
}
id = tac_plus-ng {
    log authentication = stderr
    log authorization = stderr
    log accounting = stderr

    # Authenticate against local Linux accounts (/etc/passwd + /etc/shadow) via PAM.
    # The PAM service name must exist under /etc/pam.d/ (commonly "tac_plus").
    mavis module = pam {
        # exec = /usr/local/lib/mavis/pammavis -s tac_plus
    }
    login backend = mavis

    # Managed by Tacacs Manager — rendered AAA objects live here:
    include /etc/tac_plus-ng/aaa.cfg
}
```

## Nautobot REST API endpoints

All six models are exposed under `/api/plugins/tacacs-manager/`:

| Endpoint | Model |
|---|---|
| `servers/` | TacacsServer |
| `clients/` | TacacsClient |
| `users/` | TacacsUser |
| `groups/` | TacacsGroup |
| `profiles/` | TacacsProfile |
| `rules/` | TacacsRule |

Example:

```bash
curl -s -H "Authorization: Token $NAUTOBOT_TOKEN" \
     "https://nautobot.example.com/api/plugins/tacacs-manager/profiles/" | jq
```

!!! note
    In Nautobot 3.0, many-to-many fields are excluded from REST responses by default. To
    include a user's `groups`, pass `?exclude_m2m=false`.

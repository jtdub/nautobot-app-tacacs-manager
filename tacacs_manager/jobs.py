"""Nautobot Jobs for the TACACS Manager app.

`DeployTacacsConfig` renders the `aaa.cfg` include from the data models, copies it to the
tac_plus-ng server over SSH (plain Paramiko/SCP — the target is a Linux host, not a network
device), validates it *in the context of the base config* with `tac_plus-ng -P`, swaps it in,
sends SIGHUP to reload, and verifies the daemon.

Approval (Nautobot 3.0): there is no `approval_required` Job attribute anymore. To require
approval, an operator creates an ApprovalWorkflowDefinition (Admin UI -> Approvals -> Workflow
Definitions) targeting `extras | scheduled job` with a constraint such as
`{"job_model__name": "Deploy tac_plus-ng configuration"}`. See docs/README for setup.
"""

import difflib
import io
import shlex

from nautobot.apps.jobs import BooleanVar, DryRunVar, Job, ObjectVar, register_jobs
from nautobot.extras.choices import SecretsGroupAccessTypeChoices, SecretsGroupSecretTypeChoices

from tacacs_manager.models import TacacsServer
from tacacs_manager.rendering import mask_secrets, render_aaa_cfg

name = "TACACS Manager"  # pylint: disable=invalid-name  # Nautobot Job grouping name


class TacacsDeployError(Exception):
    """Raised to abort a deploy with a clear, logged message."""


def _load_private_key(key_str):
    """Load a private key string into a Paramiko key, trying common key types."""
    import paramiko  # pylint: disable=import-outside-toplevel

    last_exc = None
    for key_cls in (paramiko.Ed25519Key, paramiko.ECDSAKey, paramiko.RSAKey):
        try:
            return key_cls.from_private_key(io.StringIO(key_str))
        except Exception as exc:  # noqa: BLE001  # pylint: disable=broad-exception-caught
            last_exc = exc
    raise TacacsDeployError(f"Could not parse the SSH private key from the Secrets Group: {last_exc}")


class DeployTacacsConfig(Job):
    """Render and deploy the tac_plus-ng AAA configuration to a server."""

    server = ObjectVar(model=TacacsServer, description="TACACS server to deploy to.")
    show_diff = BooleanVar(default=True, description="Log a (secret-masked) diff of the proposed change.")
    dryrun = DryRunVar(description="Render and syntax-check only; do not modify the server.")

    class Meta:
        """Meta attributes."""

        name = "Deploy tac_plus-ng configuration"
        description = "Render the AAA include from Nautobot, validate it, swap it in, and SIGHUP-reload."
        dryrun_default = False
        has_sensitive_variables = False  # secrets are fetched at runtime, not passed as job inputs
        field_order = ["server", "show_diff", "dryrun"]

    # -- SSH helpers --------------------------------------------------------
    def _connect(self, server):
        import paramiko  # pylint: disable=import-outside-toplevel

        username = server.secrets_group.get_secret_value(
            access_type=SecretsGroupAccessTypeChoices.TYPE_SSH,
            secret_type=SecretsGroupSecretTypeChoices.TYPE_USERNAME,
            obj=server,
        )
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.RejectPolicy())
        client.load_system_host_keys()

        connect_kwargs = {
            "hostname": server.hostname,
            "port": server.ssh_port,
            "username": username,
            "allow_agent": False,
            "look_for_keys": False,
            "timeout": 30,
        }
        # Prefer a private key; fall back to a password if that's what the group holds.
        try:
            key_str = server.secrets_group.get_secret_value(
                access_type=SecretsGroupAccessTypeChoices.TYPE_SSH,
                secret_type=SecretsGroupSecretTypeChoices.TYPE_KEY,
                obj=server,
            )
            connect_kwargs["pkey"] = _load_private_key(key_str)
        except TacacsDeployError:
            raise
        except Exception:  # noqa: BLE001  # pylint: disable=broad-exception-caught
            # No key secret in the group; fall back to a password.
            connect_kwargs["password"] = server.secrets_group.get_secret_value(
                access_type=SecretsGroupAccessTypeChoices.TYPE_SSH,
                secret_type=SecretsGroupSecretTypeChoices.TYPE_PASSWORD,
                obj=server,
            )

        client.connect(**connect_kwargs)
        return client

    def _run(self, ssh, command, *, check=True):
        """Run a remote command; return (rc, stdout, stderr). Raise on non-zero if check."""
        self.logger.debug("remote$ %s", command)
        _stdin, stdout, stderr = ssh.exec_command(command, timeout=120)
        rc = stdout.channel.recv_exit_status()
        out = stdout.read().decode(errors="replace")
        err = stderr.read().decode(errors="replace")
        if check and rc != 0:
            raise TacacsDeployError(f"Command failed (rc={rc}): {command}\n{err or out}")
        return rc, out, err

    def _read_remote(self, ssh, path):
        rc, out, _err = self._run(ssh, f"cat {shlex.quote(path)}", check=False)
        return out if rc == 0 else ""

    def _upload(self, ssh, content, remote_path):
        from scp import SCPClient  # pylint: disable=import-outside-toplevel

        with SCPClient(ssh.get_transport()) as scp:
            scp.putfo(io.BytesIO(content.encode()), remote_path)

    # -- main ---------------------------------------------------------------
    def run(self, *, server, show_diff, dryrun):  # noqa: PLR0915  # pylint: disable=too-many-locals
        """Render, validate, deploy, and reload the AAA include on ``server``."""
        cfg_dir = server.config_dir.rstrip("/")
        include_path = f"{cfg_dir}/{server.include_filename}"
        new_path = f"{include_path}.new"
        bak_path = f"{include_path}.bak"
        base_path = f"{cfg_dir}/{server.base_config_filename}"
        validate_path = f"{cfg_dir}/.tacacs_validate.cfg"

        self.logger.info("Rendering AAA config for **%s**...", server.name)
        rendered = render_aaa_cfg(server)

        ssh = self._connect(server)
        try:
            current = self._read_remote(ssh, include_path)

            if show_diff:
                diff = difflib.unified_diff(
                    mask_secrets(current).splitlines(),
                    mask_secrets(rendered).splitlines(),
                    fromfile=f"{server.include_filename} (current)",
                    tofile=f"{server.include_filename} (proposed)",
                    lineterm="",
                )
                diff_text = "\n".join(diff) or "(no changes)"
                self.logger.info("Proposed change (secrets masked):\n```\n%s\n```", diff_text)

            # Upload the candidate include and build a context-aware validation config.
            self._upload(ssh, rendered, new_path)
            # Validate the new include *in context*: take the base config and repoint its
            # `include` at the candidate file. Done in Python (not sed) to stay injection-safe.
            base_content = self._read_remote(ssh, base_path)
            if not base_content:
                raise TacacsDeployError(f"Base config not found or empty at {base_path}.")
            if server.include_filename not in base_content:
                self.logger.warning(
                    "Base config does not reference '%s' — validation may not cover the include.",
                    server.include_filename,
                )
            validate_content = base_content.replace(server.include_filename, f"{server.include_filename}.new")
            self._upload(ssh, validate_content, validate_path)
            self.logger.info("Syntax-checking with `%s -P`...", server.binary_path)
            self._run(ssh, f"{shlex.quote(server.binary_path)} -P {shlex.quote(validate_path)}")
            self.logger.success("Syntax check passed.")

            if dryrun:
                self.logger.warning("Dry-run: validated only, no changes applied.")
                self._run(ssh, f"rm -f {shlex.quote(new_path)} {shlex.quote(validate_path)}", check=False)
                return "Dry-run complete — configuration is valid."

            # Swap in: back up current, move candidate into place.
            self._run(ssh, f"cp -p {shlex.quote(include_path)} {shlex.quote(bak_path)}", check=False)
            self._run(ssh, f"mv {shlex.quote(new_path)} {shlex.quote(include_path)}")
            self._run(ssh, f"rm -f {shlex.quote(validate_path)}", check=False)

            # Reload (SIGHUP) and verify.
            self.logger.info("Reloading daemon: `%s`", server.reload_command)
            try:
                self._run(ssh, server.reload_command)
                self._verify(ssh)
            except TacacsDeployError as exc:
                self.logger.error("Reload/verify failed (%s) — restoring previous config.", exc)
                self._run(ssh, f"mv {shlex.quote(bak_path)} {shlex.quote(include_path)}", check=False)
                self._run(ssh, server.reload_command, check=False)
                raise

            self.logger.success("Deployed and reloaded tac_plus-ng on **%s**.", server.name)
            return "Deploy complete."
        finally:
            ssh.close()

    def _verify(self, ssh):
        """Best-effort check that the daemon is alive after reload."""
        rc, out, _ = self._run(ssh, "systemctl is-active tac_plus-ng", check=False)
        if rc == 0 and "active" in out:
            self.logger.info("Daemon is active.")
            return
        rc, _out, _ = self._run(ssh, "pgrep -x tac_plus-ng", check=False)
        if rc != 0:
            raise TacacsDeployError("tac_plus-ng does not appear to be running after reload.")
        self.logger.info("Daemon process present.")


register_jobs(DeployTacacsConfig)

"""Tests for the DeployTacacsConfig Job.

These mock the SSH layer and use a stand-in server so the deploy *sequence logic* (diff,
syntax-check, dry-run vs. apply, rollback) is tested without a live host or full DB fixture.
"""

from types import SimpleNamespace
from unittest import TestCase, mock

from tacacs_manager.jobs import DeployTacacsConfig, TacacsDeployError

RENDERED = "device rtr1 {\n    address = 10.1.1.1\n    key = s3cr3t\n}\n"
BASE_CFG = "id = tac_plus-ng {\n    include /etc/tac_plus-ng/aaa.cfg\n}\n"


def _server():
    return SimpleNamespace(
        name="tac1",
        hostname="10.0.0.5",
        ssh_port=22,
        config_dir="/etc/tac_plus-ng",
        include_filename="aaa.cfg",
        base_config_filename="tac_plus-ng.cfg",
        binary_path="tac_plus-ng",
        reload_command="systemctl reload tac_plus-ng",
        secrets_group=mock.Mock(),
    )


def _job():
    job = DeployTacacsConfig.__new__(DeployTacacsConfig)  # avoid Nautobot Job.__init__ wiring
    job.logger = mock.MagicMock()
    return job


class DeployJobSequenceTest(TestCase):
    """Tests for the DeployTacacsConfig deploy sequence."""

    def _patches(self, job, *, current="", syntax_ok=True):
        run = mock.MagicMock()

        def fake_run(ssh, command, *, check=True):  # pylint: disable=unused-argument
            # Signature mirrors DeployTacacsConfig._run; ssh/check are accepted but unused.
            if "-P" in command and not syntax_ok:
                raise TacacsDeployError("syntax error")
            return (0, "active", "")

        run.side_effect = fake_run
        return mock.patch.multiple(
            job,
            _connect=mock.MagicMock(return_value=mock.MagicMock()),
            _read_remote=mock.MagicMock(side_effect=[current, BASE_CFG]),
            _upload=mock.MagicMock(),
            _run=run,
            _verify=mock.MagicMock(),
        ), run

    def test_dryrun_validates_without_applying(self):
        job = _job()
        ctx, run = self._patches(job, current="old aaa\n")
        with mock.patch("tacacs_manager.jobs.render_aaa_cfg", return_value=RENDERED), ctx:
            result = job.run(server=_server(), show_diff=True, dryrun=True)
        self.assertIn("Dry-run", result)
        # No swap into the live include path on a dry run.
        applied = [
            c
            for c in run.call_args_list
            if "mv " in c.args[1] and "aaa.cfg.new" in c.args[1] and c.args[1].endswith("/aaa.cfg")
        ]
        self.assertEqual(applied, [])

    def test_apply_swaps_and_reloads(self):
        job = _job()
        ctx, run = self._patches(job, current="old aaa\n")
        with mock.patch("tacacs_manager.jobs.render_aaa_cfg", return_value=RENDERED), ctx:
            result = job.run(server=_server(), show_diff=False, dryrun=False)
        self.assertIn("complete", result.lower())
        commands = " ".join(c.args[1] for c in run.call_args_list)
        self.assertIn("mv /etc/tac_plus-ng/aaa.cfg.new /etc/tac_plus-ng/aaa.cfg", commands)
        self.assertIn("systemctl reload tac_plus-ng", commands)

    def test_syntax_failure_aborts(self):
        job = _job()
        ctx, _run = self._patches(job, current="old\n", syntax_ok=False)
        with mock.patch("tacacs_manager.jobs.render_aaa_cfg", return_value=RENDERED), ctx:
            with self.assertRaises(TacacsDeployError):
                job.run(server=_server(), show_diff=False, dryrun=False)

    def test_diff_is_masked(self):
        job = _job()
        ctx, _run = self._patches(job, current="device rtr1 {\n    key = OLDKEY\n}\n")
        with mock.patch("tacacs_manager.jobs.render_aaa_cfg", return_value=RENDERED), ctx:
            job.run(server=_server(), show_diff=True, dryrun=True)
        logged = " ".join(str(c) for c in job.logger.info.call_args_list)
        self.assertNotIn("OLDKEY", logged)
        self.assertNotIn("s3cr3t", logged)

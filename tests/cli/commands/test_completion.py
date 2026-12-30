"""Unit tests for eeroctl.commands.completion module.

Tests cover:
- completion bash command
- completion zsh command
- completion fish command
- the scripts speaking Click 8's completion protocol (issue #167)
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from click.shell_completion import get_completion_class
from click.testing import CliRunner

import eeroctl
from eeroctl.main import cli

SHELLS = ("bash", "zsh", "fish")


def _click_source(shell: str) -> str:
    """Click's own completion script for the installed `eero` command."""
    comp_cls = get_completion_class(shell)
    assert comp_cls is not None
    return comp_cls(cli, {}, "eero", "_EERO_COMPLETE").source()


def _bash_at_least_4_4() -> bool:
    bash = shutil.which("bash")
    if bash is None:
        return False
    probe = subprocess.run(  # noqa: S603
        [bash, "--norc", "--noprofile", "-c", "echo ${BASH_VERSINFO[0]} ${BASH_VERSINFO[1]}"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    return tuple(int(part) for part in probe.stdout.split()) >= (4, 4)


class TestCompletionGroup:
    """Tests for the completion command group."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_completion_help(self, runner):
        """Test completion group shows help."""
        result = runner.invoke(cli, ["completion", "--help"])

        assert result.exit_code == 0
        assert "Generate shell completion" in result.output
        assert "bash" in result.output
        assert "zsh" in result.output
        assert "fish" in result.output


class TestCompletionBash:
    """Tests for completion bash command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_completion_bash_help(self, runner):
        """Test completion bash shows help."""
        result = runner.invoke(cli, ["completion", "bash", "--help"])

        assert result.exit_code == 0
        assert "Generate bash completion" in result.output

    def test_completion_bash_generates_script(self, runner):
        """Test completion bash generates a valid script."""
        result = runner.invoke(cli, ["completion", "bash"])

        assert result.exit_code == 0
        # Verify it outputs bash completion script elements
        assert "_eero_completion" in result.output
        assert "COMPREPLY" in result.output
        assert "complete" in result.output


class TestCompletionZsh:
    """Tests for completion zsh command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_completion_zsh_help(self, runner):
        """Test completion zsh shows help."""
        result = runner.invoke(cli, ["completion", "zsh", "--help"])

        assert result.exit_code == 0
        assert "Generate zsh completion" in result.output

    def test_completion_zsh_generates_script(self, runner):
        """Test completion zsh generates a valid script."""
        result = runner.invoke(cli, ["completion", "zsh"])

        assert result.exit_code == 0
        # Verify it outputs zsh completion script elements
        assert "#compdef" in result.output
        assert "_eero" in result.output
        assert "compdef" in result.output


class TestCompletionFish:
    """Tests for completion fish command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_completion_fish_help(self, runner):
        """Test completion fish shows help."""
        result = runner.invoke(cli, ["completion", "fish", "--help"])

        assert result.exit_code == 0
        assert "Generate fish completion" in result.output

    def test_completion_fish_generates_script(self, runner):
        """Test completion fish generates a valid script."""
        result = runner.invoke(cli, ["completion", "fish"])

        assert result.exit_code == 0
        # Verify it outputs fish completion script elements
        assert "_eero_completion" in result.output
        assert "complete" in result.output
        assert "eero" in result.output


class TestCompletionClick8Protocol:
    """The printed scripts must work with the installed Click (issue #167)."""

    @pytest.fixture(autouse=True)
    def _isolated_home(self, tmp_path, monkeypatch):
        """Keep the CLI's config writes out of the real HOME."""
        monkeypatch.setenv("HOME", str(tmp_path))
        monkeypatch.setenv("EEROCTL_CONFIG_DIR", str(tmp_path / "config"))

    @pytest.mark.parametrize("shell", SHELLS)
    def test_script_is_clicks_own_source(self, cli_runner, shell):
        """Test each script uses `<shell>_complete` and matches Click's source()."""
        result = cli_runner.invoke(cli, ["completion", shell])

        assert result.exit_code == 0
        assert f"_EERO_COMPLETE={shell}_complete" in result.stdout
        assert f"complete_{shell}" not in result.stdout
        assert result.stdout == _click_source(shell) + "\n"

    def test_bash_complete_request_completes_network(self, cli_runner):
        """Test the request from the issue's repro yields `network`."""
        result = cli_runner.invoke(
            cli,
            prog_name="eero",
            env={
                "COMP_WORDS": "eero netw",
                "COMP_CWORD": "1",
                "_EERO_COMPLETE": "bash_complete",
            },
        )

        assert result.exit_code == 0
        assert result.stdout.splitlines() == ["plain,network"]

    def test_old_bash_warning_stays_off_stdout(self, cli_runner, tmp_path, monkeypatch):
        """Test Click's bash version warning goes to stderr, not into the script."""
        fake_bash = tmp_path / "bash"
        fake_bash.write_text("#!/bin/sh\necho '3.2.57(1)-release'\n")
        fake_bash.chmod(0o755)
        monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")

        result = cli_runner.invoke(cli, ["completion", "bash"])
        warning = "Shell completion is not supported for Bash versions older than 4.4."

        assert result.exit_code == 0
        assert warning in result.stderr
        assert warning not in result.stdout
        assert result.stdout.startswith("_eero_completion()")
        assert result.stdout == _click_source("bash") + "\n"

    @pytest.mark.parametrize("shell", SHELLS)
    @pytest.mark.parametrize("options", [["--output", "json"], ["--quiet"]], ids=["json", "quiet"])
    def test_global_options_do_not_alter_script(self, cli_runner, options, shell):
        """Test global options leave the script untouched."""
        result = cli_runner.invoke(cli, [*options, "completion", shell])

        assert result.exit_code == 0
        assert result.stdout == _click_source(shell) + "\n"


@pytest.mark.skipif(not _bash_at_least_4_4(), reason="requires bash >= 4.4")
class TestCompletionBashEndToEnd:
    """Drive the printed bash script in a real shell."""

    def test_tab_completes_network(self, tmp_path: Path):
        """Test eval'ing the script and completing `eero netw` offers `network`."""
        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        shim = bin_dir / "eero"
        # argv[0] is what Click derives the prog name and _EERO_COMPLETE from.
        shim.write_text(
            "#!/bin/sh\n"
            f'exec "{sys.executable}" -c '
            '\'import sys; sys.argv[0] = "eero"; '
            'from eeroctl.main import main; main()\' "$@"\n'
        )
        shim.chmod(0o755)

        # Built from scratch so nothing from the user's HOME or config leaks in.
        env = {
            "HOME": str(tmp_path),
            "EEROCTL_CONFIG_DIR": str(tmp_path / "config"),
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "PYTHONPATH": str(Path(eeroctl.__file__).parents[1]),
        }
        script = """
set -e
source_script="$(eero completion bash)"
eval "$source_script"
read -ra spec <<< "$(complete -p eero)"
for i in "${!spec[@]}"; do
    [[ ${spec[i]} == -F ]] && func=${spec[i+1]}
done
COMP_WORDS=(eero netw)
COMP_CWORD=1
"$func" eero netw eero
printf '%s\\n' "${COMPREPLY[@]}"
"""
        bash = shutil.which("bash")
        assert bash is not None

        result = subprocess.run(  # noqa: S603
            [bash, "--norc", "--noprofile", "-c", script],
            capture_output=True,
            text=True,
            env=env,
            cwd=tmp_path,
            timeout=60,
        )

        assert result.returncode == 0, result.stderr
        assert result.stdout.splitlines() == ["network"], result.stderr

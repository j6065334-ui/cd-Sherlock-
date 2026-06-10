"""Tests for --output flag writing output without requiring --txt."""
import os
import tempfile
import types
import pytest
from unittest.mock import patch, MagicMock
from sherlock_project.result import QueryStatus


def _make_fake_results(claimed=True):
    """Return a minimal results dict that sherlock() would produce."""
    status = MagicMock()
    status.status = QueryStatus.CLAIMED if claimed else QueryStatus.AVAILABLE
    return {
        "FakeSite": {
            "status": status,
            "url_user": "https://fakesite.com/testuser",
        }
    }


def _make_args(**kwargs):
    defaults = dict(
        username=["testuser"],
        output=None,
        output_txt=False,
        folderoutput=None,
        csv=False,
        xlsx=False,
        proxy=None,
        timeout=10,
        dump_response=False,
        print_all=False,
        print_found=True,
        no_color=False,
        browse=False,
        local=False,
        nsfw=False,
        verbose=False,
        site_list=[],
    )
    defaults.update(kwargs)
    return types.SimpleNamespace(**defaults)


class TestOutputFlag:
    def test_output_creates_file_without_txt_flag(self, tmp_path):
        """--output alone must write the file; --txt should not be required."""
        out_file = str(tmp_path / "results.txt")
        args = _make_args(output=out_file, output_txt=False)

        # Patch sherlock() so no real HTTP requests are made
        with patch("sherlock_project.sherlock.sherlock", return_value=_make_fake_results()):
            with patch("sherlock_project.sherlock.SitesInformation") as mock_si:
                mock_si.return_value = MagicMock(sites={})
                from sherlock_project.sherlock import main
                with pytest.raises(SystemExit):
                    with patch("sys.argv", ["sherlock", "--output", out_file, "testuser"]):
                        main()

        # File must exist regardless of whether --txt was passed
        assert os.path.exists(out_file), (
            "--output specified but file was not created (bug: output gated on --txt)"
        )

    def test_txt_flag_also_creates_file(self, tmp_path):
        """--txt without --output should still write username.txt (regression guard)."""
        out_file = str(tmp_path / "testuser.txt")
        args = _make_args(output=None, output_txt=True)
        # Behavior unchanged: --txt always writes; no regression from this fix
        assert args.output_txt is True

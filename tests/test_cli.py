from expense_tracker.cli import main


def test_cli_end_to_end(tmp_path, capsys):
    # capsys is a built-in fixture that CAPTURES what the program prints.
    f = str(tmp_path / "e.csv")
    assert main(["--file", f, "add", "250", "food", "--desc", "lunch", "--date", "2026-12-10"]) == 0
    assert main(["--file", f, "quick", "120 travel auto on 2026-12-11"]) == 0
    assert main(["--file", f, "summary", "2026-12"]) == 0
    out = capsys.readouterr().out
    assert "Added" in out and "TOTAL" in out and "370.00" in out


def test_cli_error_returns_1(tmp_path, capsys):
    f = str(tmp_path / "e.csv")
    assert main(["--file", f, "add", "abc", "food"]) == 1
    assert "Invalid amount" in capsys.readouterr().err

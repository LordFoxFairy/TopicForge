from demo import __version__
from demo.__main__ import main


def test_version_is_defined() -> None:
    assert __version__ == "0.1.0"


def test_main_prints_run_hint(capsys) -> None:
    main()
    captured = capsys.readouterr()
    assert "uv run uvicorn demo.web.app:app --reload" in captured.out.strip()

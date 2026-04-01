from demo import __version__
from demo.__main__ import main


def test_version_is_defined() -> None:
    assert __version__ == "0.1.0"


def test_main_prints_ready_message(capsys) -> None:
    main()
    captured = capsys.readouterr()
    assert captured.out.strip() == "demo workspace is ready"

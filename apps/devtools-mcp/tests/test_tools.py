
from types import SimpleNamespace

from devtools_mcp import server
from devtools_mcp.server import (
    explain_cron,
    validate_json,
    generate_uuid,
)


def test_explain_cron():
    result = explain_cron("0 9 * * 1-5")

    assert result["valid"] is True
    assert result["fields"]["hour"] == "9"


def test_invalid_cron():
    result = explain_cron("invalid")

    assert result["valid"] is False


def test_valid_json():
    result = validate_json('{"name": "Ashim"}')

    assert result["valid"] is True
    assert "formatted" in result


def test_invalid_json():
    result = validate_json('{"name": }')

    assert result["valid"] is False
    assert "error" in result


def test_generate_uuid():
    result = generate_uuid(5)

    assert result["success"] is True
    assert result["count"] == 5
    assert len(set(result["uuids"])) == 5


def test_uuid_quantity_limit():
    result = generate_uuid(30)

    assert result["success"] is False


def test_stdio_startup_log_does_not_pollute_stdout(monkeypatch, capsys):
    monkeypatch.setattr(server.sys, "argv", ["devtools-mcp", "--transport", "stdio"])
    monkeypatch.setattr(server, "mcp", SimpleNamespace(run=lambda **kwargs: None))

    server.main()

    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Starting DevTools MCP using stdio" in captured.err

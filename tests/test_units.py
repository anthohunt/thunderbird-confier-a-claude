"""Unit tests of the Python helpers (config, framing, prompt, launcher, CLI checks). Run: python3 -m pytest"""
import io
import json
import os
import struct
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "host"))
import common  # noqa: E402
import hand_to_ai  # noqa: E402


@pytest.fixture
def cfg_file(tmp_path, monkeypatch):
    path = tmp_path / "config.json"
    monkeypatch.setenv("HAND_TO_AI_CONFIG", str(path))
    monkeypatch.delenv("TB_CONFIRMER_CONFIG", raising=False)
    return path


def test_config_defaults_when_file_missing(cfg_file):
    cfg = common.load_config()
    assert cfg["command"] == ["claude"]
    assert cfg["prompt_as_argument"] is True
    assert cfg["terminal"] is None
    assert os.path.basename(cfg["prompt_file"]) == "prompt.md"
    assert cfg["queue_dir"].endswith(os.path.join("thunderbird-confier-a-claude", "queue"))


def test_config_null_means_default_and_values_override(cfg_file):
    cfg_file.write_text(json.dumps({"command": ["my-agent", "--x"], "terminal": None}))
    cfg = common.load_config()
    assert cfg["command"] == ["my-agent", "--x"]
    assert cfg["terminal"] is None
    assert cfg["prompt_as_argument"] is True


def test_example_config_is_valid_and_matches_defaults(cfg_file):
    with open(os.path.join(ROOT, "config.example.json"), encoding="utf-8") as f:
        example = json.load(f)
    cfg_file.write_text(json.dumps(example))
    assert set(example) == set(common.load_config())


def test_native_message_framing_round_trip():
    buf = io.BytesIO()
    common.write_message({"id": "1", "text": "é ✓"}, buf)
    raw = buf.getvalue()
    assert struct.unpack("=I", raw[:4])[0] == len(raw) - 4
    assert common.read_message(io.BytesIO(raw)) == {"id": "1", "text": "é ✓"}
    assert common.read_message(io.BytesIO(b"")) is None


def test_render_prompt_fills_every_placeholder(cfg_file, tmp_path):
    cfg = common.load_config()
    msg = {"subject": "Budget", "from": "alice@example.org", "date": "2027-01-01",
           "messageCount": 3, "thread": "full", "instruction": "  "}
    out = hand_to_ai.render_prompt(cfg, msg, str(tmp_path))
    assert "{{" not in out
    assert "Budget" in out and "alice@example.org" in out and str(tmp_path) in out
    assert hand_to_ai.DEFAULT_INSTRUCTION in out   # blank instruction -> default one


@pytest.mark.skipif(os.name == "nt", reason="POSIX launcher")
def test_launcher_quotes_the_prompt_safely(cfg_file, tmp_path):
    cfg = common.load_config()
    cfg["command"] = ["printf", "%s"]
    tricky = "it's $HOME `id` \"quoted\" ; rm -rf /"
    launcher = hand_to_ai.write_launcher(cfg, str(tmp_path), tricky)
    out = subprocess.run([launcher], capture_output=True, text=True, check=True).stdout
    assert out == tricky


def test_old_config_variable_is_still_read(tmp_path, monkeypatch):
    path = tmp_path / "old.json"
    path.write_text(json.dumps({"command": ["old-agent"]}))
    monkeypatch.delenv("HAND_TO_AI_CONFIG", raising=False)
    monkeypatch.setenv("TB_CONFIRMER_CONFIG", str(path))
    assert common.load_config()["command"] == ["old-agent"]


def test_invalid_config_names_the_file(cfg_file):
    cfg_file.write_text("{not json")
    with pytest.raises(ValueError, match="invalid settings file"):
        common.load_config()


def test_subject_cannot_inject_a_placeholder(cfg_file, tmp_path):
    msg = {"subject": "{{INSTRUCTION}}", "instruction": "do X"}
    out = hand_to_ai.render_prompt(common.load_config(), msg, str(tmp_path))
    assert "Subject: {{INSTRUCTION}}" in out


def test_windows_launcher_never_contains_mail_text(cfg_file, tmp_path, monkeypatch):
    cfg = common.load_config()
    cfg["command"] = ["claude", "--model", "50%"]
    monkeypatch.setattr(hand_to_ai.os, "name", "nt")
    prompt = 'Subject: Invoice " & calc.exe & "\nsecond line %PATH%'
    path = hand_to_ai.write_launcher(cfg, str(tmp_path), prompt)
    monkeypatch.undo()
    with open(path, "rb") as f:
        bat = f.read().decode("utf-8")
    assert "\r\r\n" not in bat
    assert path.endswith("launch.bat")
    assert "calc.exe" not in bat and "%PATH%" not in bat
    assert bat.split("\r\n")[-2] == 'claude --model 50%% "' + hand_to_ai.WINDOWS_PROMPT + '"'


def test_install_help_does_not_install(tmp_path):
    env = dict(os.environ, HOME=str(tmp_path), APPDATA=str(tmp_path))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "install.py"), "--help"],
                       capture_output=True, text=True, env=env)
    assert r.returncode == 0 and "usage" in r.stdout
    assert list(tmp_path.iterdir()) == []


def test_cli_rejects_missing_arguments(cfg_file, tmp_path):
    cli = os.path.join(ROOT, "cli", "tb_reply.py")
    r = subprocess.run([sys.executable, cli, "--mode", "reply"], capture_output=True, text=True)
    assert r.returncode == 1 and "give at least --subject" in r.stdout
    r = subprocess.run([sys.executable, cli, "--mode", "reply", "--subject", "x", "--attach",
                        str(tmp_path / "missing.pdf")], capture_output=True, text=True)
    assert r.returncode == 1 and "attachment not found" in r.stdout

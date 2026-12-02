#!/usr/bin/env python3
"""One-shot native host "hand_to_ai", started by Thunderbird when the user hands a mail over.

Receives {folderAbs, subject, from, date, messageCount, thread, instruction}, writes
INSTRUCTIONS.md and a small launcher script in the mail folder, then starts the configured
command-line agent in a terminal window. Answers {ok: true} or {ok: false, error}.
Set HAND_TO_AI_DRY_RUN=1 to write the files without starting anything (tests).
"""
import os
import re
import shlex
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_config, read_message, write_message  # noqa: E402

DEFAULT_INSTRUCTION = "Read the thread and the attachments, then summarise what matters and what is expected of the user."
# Windows .bat files cannot carry arbitrary text safely (cmd expands %, &, | and line breaks),
# so on Windows the agent gets this fixed pointer to INSTRUCTIONS.md instead of the full prompt.
WINDOWS_PROMPT = "Read INSTRUCTIONS.md in the current folder and follow it."
PLACEHOLDER = re.compile(r"\{\{(SUBJECT|FROM|DATE|COUNT|THREAD|FOLDER|INSTRUCTION)\}\}")


def render_prompt(cfg, msg, folder):
    with open(cfg["prompt_file"], encoding="utf-8") as f:
        template = f.read()
    instruction = (msg.get("instruction") or "").strip() or DEFAULT_INSTRUCTION
    values = {
        "SUBJECT": str(msg.get("subject", "")),
        "FROM": str(msg.get("from", "")),
        "DATE": str(msg.get("date", "")),
        "COUNT": str(msg.get("messageCount", "")),
        "THREAD": str(msg.get("thread", "")),
        "FOLDER": folder,
        "INSTRUCTION": "Instruction from the user: " + instruction,
    }
    # One pass: a subject that contains "{{INSTRUCTION}}" stays literal text.
    return PLACEHOLDER.sub(lambda m: values[m.group(1)], template)


def write_launcher(cfg, folder, prompt):
    """Launcher script in the folder: avoids every quoting problem between terminal and shell."""
    cmd = list(cfg["command"])
    if os.name == "nt":
        if cfg["prompt_as_argument"]:
            cmd.append(WINDOWS_PROMPT)
        path = os.path.join(folder, "launch.bat")
        # The command comes from the user's own config; double % so cmd does not expand it.
        quoted = " ".join(subprocess.list2cmdline([c]) for c in cmd).replace("%", "%%")
        with open(path, "w", encoding="utf-8", newline="") as f:  # CRLF written as is, not doubled
            f.write('@echo off\r\ncd /d "%~dp0"\r\n' + quoted + "\r\n")
        return path
    if cfg["prompt_as_argument"]:
        cmd.append(prompt)
    ext = ".command" if sys.platform == "darwin" else ".sh"
    path = os.path.join(folder, "launch" + ext)
    with open(path, "w", encoding="utf-8") as f:
        f.write('#!/bin/sh\ncd "$(dirname "$0")" || exit 1\nexec ' + " ".join(shlex.quote(c) for c in cmd) + "\n")
    os.chmod(path, 0o755)
    return path


def terminal_prefix(cfg):
    if cfg.get("terminal"):
        return list(cfg["terminal"])
    if os.name == "nt":
        return ["cmd", "/c", "start", ""]
    if sys.platform == "darwin":
        return ["open"]
    for name, prefix in (("x-terminal-emulator", ["-e"]), ("gnome-terminal", ["--"]), ("konsole", ["-e"]),
                         ("xfce4-terminal", ["-x"]), ("xterm", ["-e"])):
        if shutil.which(name):
            return [name] + prefix
    raise RuntimeError('no terminal emulator found: set "terminal" in config.json')


def handle(msg):
    folder = msg.get("folderAbs")
    if not folder:
        raise RuntimeError("Thunderbird did not report where the mail folder was saved (downloads.search failed)")
    if not os.path.isdir(folder):
        raise RuntimeError("mail folder not found: %r" % (folder,))
    cfg = load_config()
    prompt = render_prompt(cfg, msg, folder)
    with open(os.path.join(folder, "INSTRUCTIONS.md"), "w", encoding="utf-8") as f:
        f.write(prompt)
    launcher = write_launcher(cfg, folder, prompt)
    if os.environ.get("HAND_TO_AI_DRY_RUN"):
        return {"ok": True, "dryRun": True, "launcher": launcher}
    cmd = terminal_prefix(cfg) + [launcher]
    kwargs = {"cwd": folder, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        # Thunderbird runs native hosts in a job object that is closed with the host: without
        # CREATE_BREAKAWAY_FROM_JOB the agent's window dies as soon as this host exits.
        kwargs["creationflags"] = 0x00000008 | 0x00000200 | 0x01000000  # DETACHED_PROCESS |
        # CREATE_NEW_PROCESS_GROUP | CREATE_BREAKAWAY_FROM_JOB
    else:
        kwargs["start_new_session"] = True
    try:
        subprocess.Popen(cmd, **kwargs)
    except OSError:
        if os.name != "nt":
            raise
        kwargs["creationflags"] &= ~0x01000000  # the job may forbid breakaway: start it anyway
        subprocess.Popen(cmd, **kwargs)
    return {"ok": True, "launcher": launcher}


def main():
    msg = read_message()
    if msg is None:
        return
    try:
        write_message(handle(msg))
    except Exception as e:  # noqa: BLE001 - the extension shows the text in a notification
        write_message({"ok": False, "error": "%s: %s" % (type(e).__name__, e)})


if __name__ == "__main__":
    main()

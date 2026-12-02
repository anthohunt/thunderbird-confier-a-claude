"""End-to-end tests of the native hosts and the CLI, with a fake extension speaking the
native-messaging protocol on stdio. No Thunderbird needed.

Run: python3 -m pytest      (or: python3 tests/test_hosts.py, which prints one OK line per test)
"""
import base64
import json
import os
import struct
import subprocess
import sys
import tempfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
# A portable stand-in for the agent and the terminal: Python itself.
FAKE_AGENT = [PY, "-c", "open('agent-started', 'w').close()"]
FAKE_TERMINAL = ["cmd", "/c"] if os.name == "nt" else ["sh"]


def setup_env(tmp):
    cfg_path = os.path.join(tmp, "config.json")
    queue = os.path.join(tmp, "queue")
    with open(cfg_path, "w") as f:
        json.dump({"command": FAKE_AGENT, "prompt_as_argument": False, "terminal": FAKE_TERMINAL,
                   "queue_dir": queue}, f)
    return dict(os.environ, HAND_TO_AI_CONFIG=cfg_path), queue


def frame(obj):
    d = json.dumps(obj).encode()
    return struct.pack("=I", len(d)) + d


def read_frame(stream):
    n = struct.unpack("=I", stream.read(4))[0]
    return json.loads(stream.read(n))


def unframe(raw):
    n = struct.unpack("=I", raw[:4])[0]
    return json.loads(raw[4:4 + n])


def cli(env, *args, timeout=30):
    return subprocess.run([PY, os.path.join(ROOT, "cli", "tb_reply.py")] + list(args),
                          capture_output=True, text=True, env=env, timeout=timeout)


def test_hand_to_ai(tmp_path=None):
    tmp = str(tmp_path or tempfile.mkdtemp())
    env, _ = setup_env(tmp)
    folder = os.path.join(tmp, "claude-mail", "2027-01-01_120000_quarterly-report")
    os.makedirs(folder)
    with open(os.path.join(folder, "01-message.txt"), "w") as f:
        f.write("hello")
    msg = {"folderAbs": folder, "subject": "Quarterly report", "from": "alice@example.org", "date": "2027-01-01",
           "messageCount": 1, "thread": "full", "instruction": "List the open questions."}
    p = subprocess.run([PY, os.path.join(ROOT, "host", "hand_to_ai.py")], input=frame(msg),
                       capture_output=True, env=env, timeout=20)
    resp = unframe(p.stdout)
    assert resp["ok"], resp
    with open(os.path.join(folder, "INSTRUCTIONS.md"), encoding="utf-8") as f:
        instr = f.read()
    assert "Quarterly report" in instr and "List the open questions." in instr and "{{" not in instr, instr
    marker = os.path.join(folder, "agent-started")
    for _ in range(100):   # the launcher runs detached: wait for its marker
        if os.path.exists(marker):
            break
        time.sleep(0.1)
    assert os.path.exists(marker), "agent was not started in the mail folder"
    for bad_msg, text in (({"folderAbs": os.path.join(tmp, "nonexistent")}, "not found"),
                          ({"folderAbs": None}, "did not report")):
        bad = subprocess.run([PY, os.path.join(ROOT, "host", "hand_to_ai.py")], input=frame(bad_msg),
                             capture_output=True, env=env, timeout=20)
        resp = unframe(bad.stdout)
        assert resp["ok"] is False and text in resp["error"], resp
    print("OK: hand_to_ai writes INSTRUCTIONS.md, starts the agent in the folder, reports a missing folder")


def test_bridge(tmp_path=None):
    tmp = str(tmp_path or tempfile.mkdtemp())
    env, queue = setup_env(tmp)
    host = subprocess.Popen([PY, os.path.join(ROOT, "host", "bridge_host.py")],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env)
    seen = []

    def fake_extension():   # answers every command like reply.js would
        while True:
            try:
                cmd = read_frame(host.stdout)
            except (struct.error, ValueError, OSError):
                return
            seen.append(cmd)
            ans = {"id": cmd["id"], "ok": True}
            if cmd["action"] == "ping":
                ans.update(pong=True, tb="140.0")
            else:
                ans.update(matched={"subject": cmd.get("subject")}, subject="Re: " + str(cmd.get("subject")),
                           attached=[a["name"] for a in cmd.get("attachments", [])])
            host.stdin.write(frame(ans))
            host.stdin.flush()

    threading.Thread(target=fake_extension, daemon=True).start()
    try:
        r = cli(env, "--ping")
        assert r.returncode == 0 and json.loads(r.stdout)["pong"], r.stdout
        body = os.path.join(tmp, "body.html")
        with open(body, "w") as f:
            f.write("<p>Thanks, see attached.</p>")
        att = os.path.join(tmp, "report, final.pdf")   # a comma in the name must not split it
        with open(att, "wb") as f:
            f.write(b"%PDF-1.4 test")
        r = cli(env, "--mode", "replyAll", "--subject", "Quarterly report", "--author", "alice",
                "--body-file", body, "--attach", att, "--cc", "bob@example.org")
        out = json.loads(r.stdout)
        assert r.returncode == 0 and out["attached"] == ["report, final.pdf"], r.stdout
        cmd = seen[-1]
        assert cmd["action"] == "replyAll" and cmd["author"] == "alice" and cmd["cc"] == ["bob@example.org"]
        assert cmd["body"] == "<p>Thanks, see attached.</p>"
        assert base64.b64decode(cmd["attachments"][0]["dataB64"]) == b"%PDF-1.4 test"
        assert cmd["attachments"][0]["contentType"] == "application/pdf"
        r = cli(env, "--mode", "new", "--subject", "x")
        assert r.returncode == 1 and "requires --to" in r.stdout
        big = os.path.join(tmp, "big.bin")
        with open(big, "wb") as f:
            f.write(b"\0" * 800 * 1024)
        r = cli(env, "--mode", "reply", "--subject", "x", "--attach", big)
        assert r.returncode == 1 and "too large" in r.stdout, r.stdout
        print("OK: bridge host + CLI round trip (ping, reply all with body/cc/attachment, argument checks)")
    finally:
        host.terminate()
        host.wait(timeout=10)
    # no extension answering -> CLI times out cleanly and leaves no stale command
    r = cli(env, "--ping", "--timeout", "2")
    assert r.returncode == 1 and "timeout" in r.stdout
    assert not [f for f in os.listdir(os.path.join(queue, "inbox")) if f.endswith(".json")], "stale command left"
    print("OK: timeout when Thunderbird is not connected")


if __name__ == "__main__":
    test_hand_to_ai()
    test_bridge()

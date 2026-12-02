**English** · [Français](README.fr.md)

[![tests](https://github.com/anthohunt/thunderbird-confier-a-claude/actions/workflows/tests.yml/badge.svg)](https://github.com/anthohunt/thunderbird-confier-a-claude/actions/workflows/tests.yml) ![Thunderbird 115+](https://img.shields.io/badge/Thunderbird-115%2B-0a84ff) ![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776ab) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green)

# Hand to AI for Thunderbird

**Right-click an email in Thunderbird to hand its thread to a command-line AI agent; a command then opens pre-filled replies in Thunderbird that you send yourself.**

Why: an agent such as Claude Code works on files, while a long thread with attachments lives in the email client. Copying it by hand is slow, and letting an agent send email is risky. This add-on moves the thread to a folder in one click and brings the answer back as a draft window you review.

![Right-click a thread, Hand to AI, the thread lands in a folder, Claude Code drafts the answer, a Reply all opens pre-filled in Thunderbird](docs/demo.gif)

<details><summary>French version</summary>

![Clic droit sur un fil, Hand to AI, le fil arrive dans un dossier, Claude Code rédige la réponse, une réponse à tous s'ouvre pré-remplie dans Thunderbird](docs/demo.fr.gif)

</details>

*Thunderbird steps filmed live on a demo account with made-up emails (interface in French); Claude Code was run by hand on a copy of the exported folder (see Status).*

## Using it

- **Hand to AI.** Right-click an email, type an optional instruction, press *Hand over*.
- **One folder per email.** The whole thread (`NN-message.txt`), its attachments and the prompt (`INSTRUCTIONS.md`) go to `claude-mail/<date>_<time>_<subject>/` in Thunderbird's download folder.
- **Your agent.** Claude Code by default; any command-line agent through `config.json`.
- **Reply bridge.** `cli/tb_reply.py`, run by you or by your agent when your instruction mentions it, opens a Reply, Reply all or Forward window inside the thread, or a New one, body and attachments filled in. Nothing is sent.

The folder of the demo above, as exported:

```text
claude-mail/2026-11-17_075337_venue-for-the-march-workshop/
├── 01-ATT-quote-old-mill.pdf
├── 01-ATT-quote-riverside-hall.pdf
├── 01-message.txt          headers and text of each message
├── 02-message.txt
├── 03-message.txt
├── INSTRUCTIONS.md         the prompt (template: host/prompt.md)
├── launch.bat              launch.sh on Linux, launch.command on macOS
└── manifest.json           list of the files
```

## Architecture

![Architecture: the add-on exports the thread to a folder and calls a one-shot native host that starts the agent; the agent runs tb_reply.py, which drops a JSON command in a queue folder read by a persistent native host, which passes it to the add-on's reply.js, which opens the reply window](docs/architecture.svg)

<details><summary>French version</summary>

![Architecture : le module exporte le fil dans un dossier et appelle un hôte natif ponctuel qui lance l'agent ; l'agent lance tb_reply.py, qui dépose une commande JSON dans un dossier file lu par un hôte natif permanent, qui la passe au reply.js du module, qui ouvre la fenêtre de réponse](docs/architecture.fr.svg)

</details>

## Install

Thunderbird 115 or newer, Python 3.8 or newer, your agent's command on the PATH (default `claude`).

```bash
git clone https://github.com/anthohunt/thunderbird-confier-a-claude.git && cd thunderbird-confier-a-claude
python3 install.py             # registers the two native hosts, builds extension/hand-to-ai.xpi
python3 tests/test_hosts.py    # optional: three OK lines, no Thunderbird needed
python3 install.py --uninstall # removes the host manifests, the wrappers and the package
```

In Thunderbird: ☰ → Add-ons and Themes → ⚙ → *Debug Add-ons* → *Load Temporary Add-on…* → `extension/manifest.json` (until the next restart), or ⚙ → *Install Add-on From File…* → `extension/hand-to-ai.xpi` (unsigned: set `xpinstall.signatures.required` to `false` in the Config Editor, as for the demo, or sign it as an unlisted add-on).

<details>
<summary>Reply bridge</summary>

```bash
python3 cli/tb_reply.py --ping
python3 cli/tb_reply.py --mode replyAll --subject "Quarterly report" --body-file body.html --attach report.pdf
python3 cli/tb_reply.py --mode reply --author alice --subject "Quarterly report" --body-file body.html
python3 cli/tb_reply.py --mode forward --subject "Quarterly report" --to bob@example.org --body-file body.html
python3 cli/tb_reply.py --mode new --to a@example.org --subject "Invoices" --body-file body.html --attach inv1.pdf inv2.pdf
```

`--subject` searches the email to answer (the most recent match; add `--author` to be sure; with `new` it is the subject itself), `--new-subject` rewrites it, `--body-file` is an HTML fragment placed above the quote. The answer is one JSON line: the matched email, the subject set, the attachments added. Thunderbird must be running. Attachments travel inside one native message, limited to 1 MB by Thunderbird: about 750 KB of files per command; the CLI refuses larger commands with a clear message.
</details>

<details>
<summary>Settings</summary>

`~/.config/thunderbird-confier-a-claude/config.json` (Windows: `%APPDATA%\thunderbird-confier-a-claude\config.json`), or the file named by `HAND_TO_AI_CONFIG`. Every key is optional; see `config.example.json`.

| Key | Default | Meaning |
|---|---|---|
| `command` | `["claude"]` | Agent started in the exported folder (program and arguments). |
| `prompt_as_argument` | `true` | Adds the prompt as the last argument; it is always in `INSTRUCTIONS.md` too. |
| `terminal` | auto | Terminal prefix, e.g. `["gnome-terminal", "--"]`. |
| `prompt_file` | `host/prompt.md` | Prompt template (`{{SUBJECT}} {{FROM}} {{DATE}} {{COUNT}} {{THREAD}} {{FOLDER}} {{INSTRUCTION}}`). |
| `queue_dir` | `<config dir>/queue` | Where the CLI and the bridge host exchange commands. Anyone who can write there can open compose windows. |
</details>

## Status

| | Automatic tests (CI) | Tried with a real Thunderbird |
|---|---|---|
| Windows | yes | yes, Windows 11 and Thunderbird 159, 17/11/2026 |
| Linux | yes | no |
| macOS | yes | no |

The automatic tests (`python3 -m pytest`, `node --test tests/*.test.js`) drive the native hosts and the CLI with a simulated add-on; the add-on itself is only tried by hand.

- **Checked on 17/11/2026** on Windows 11 with Thunderbird 159: right-click export, instruction window and reply bridge (Reply all, Cc kept, attachment added) work.
- **Windows terminal.** On that date the agent's terminal did not appear when started from Thunderbird (Thunderbird ends what its native host starts). The host now starts it outside Thunderbird's job; this fix still has to be confirmed on a real Windows Thunderbird.
- **Thread** rebuilt by subject (Thunderbird has no thread API): emails with the same subject in any folder or account are included; cut at 50 messages. Attachments of type `text/*` are skipped.

## Safety

- **Nothing is sent.** The add-on opens compose windows; you press Send.
- **Privacy.** A handed-over thread is written to your download folder and read by your agent and its provider.
- **Prompt injection.** An incoming email can contain instructions aimed at the agent. The prompt tells the agent to treat the emails as data, but that is not a guarantee: run the agent with a restricted permission mode, and do not hand over emails from senders you do not trust. On Windows, the launcher never contains text from the email.
- **Native hosts** only accept this add-on's identifier (`allowed_extensions`); the queue folder is created readable by its owner only, since anyone who can write there can open compose windows.

## License

Code: Apache License 2.0 (`LICENSE`, `NOTICE`). Text and documentation: CC BY 4.0 (`LICENSE-docs`). No third-party library is included.

---

**Anthony Hunt** · [ingevision.cloud](https://ingevision.cloud/?lang=en&p=thunderbird-agent) · [LinkedIn](https://www.linkedin.com/in/anthony-hunt-3948a9196) · [GitHub](https://github.com/anthohunt)

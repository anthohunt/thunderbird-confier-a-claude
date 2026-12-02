# Changelog

## Unreleased (branch `revue-0212`)

### Fixed
- Windows: the `launch.bat` launcher no longer contains text from the email (a crafted subject could run commands through `cmd`); the agent is pointed to `INSTRUCTIONS.md` instead.
- Windows: the agent is started outside Thunderbird's job object, so its terminal should stay open (to be confirmed on a real Windows Thunderbird); `.bat` files are written with plain CRLF line endings.
- `install.py --help` prints help instead of installing; the Windows registry key path has a single separator.
- `tb_reply.py --attach` no longer splits file names on commas; commands over the 1 MB native-messaging limit are refused with a clear message.
- The add-on no longer waits forever on a download, and backs off (5 s to 5 min) when the bridge host is missing.
- Placeholders in the prompt are filled in one pass; a missing folder path gets a clear error.

### Changed
- Settings variable renamed `HAND_TO_AI_CONFIG` (`TB_CONFIRMER_CONFIG` is still read).
- Queue folders are created readable by their owner only.
- The prompt tells the agent to treat emails as data, not instructions.
- Manifest: `browser_specific_settings`, unused `accountsRead` permission removed.

### Added
- Unit tests (pytest and `node --test`), end-to-end tests runnable under pytest, GitHub Actions on Linux, macOS and Windows.

## 3.0.0 (26/10/2026)

First public version: right-click export of a thread to an AI agent, reply bridge (`tb_reply.py`), installer and simulated end-to-end tests.

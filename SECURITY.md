# Security

Please report a vulnerability privately through GitHub: *Security* tab → *Report a vulnerability* on this repository, rather than in a public issue.

What is in scope: the native hosts (`host/`), the command-line tool (`cli/`), the installer and the add-on (`extension/`). The design rules are listed in the README, section *Safety*: the add-on never sends an email, the native hosts only accept this add-on, the queue folder must stay private, and email content is untrusted input for the agent.

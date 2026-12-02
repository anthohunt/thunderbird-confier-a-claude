[English](README.md) · **Français**

[![tests](https://github.com/anthohunt/thunderbird-confier-a-claude/actions/workflows/tests.yml/badge.svg)](https://github.com/anthohunt/thunderbird-confier-a-claude/actions/workflows/tests.yml)

# Hand to AI pour Thunderbird

**Un clic droit sur un mail dans Thunderbird confie le fil à un agent IA en ligne de commande ; une commande ouvre ensuite dans Thunderbird des réponses pré-remplies que vous envoyez vous-même.**

Pourquoi : un agent comme Claude Code travaille sur des fichiers, alors qu'un long fil avec ses pièces jointes vit dans le client de messagerie. Le recopier à la main est lent, et laisser un agent envoyer des mails est risqué. Ce module met le fil dans un dossier en un clic et ramène la réponse sous forme de fenêtre de brouillon que vous relisez.

![Clic droit sur un fil, Hand to AI, le fil arrive dans un dossier, Claude Code rédige la réponse, une réponse à tous s'ouvre pré-remplie dans Thunderbird (version anglaise)](docs/demo.gif)

<details><summary>Version française</summary>

![Clic droit sur un fil, Hand to AI, le fil arrive dans un dossier, Claude Code rédige la réponse, une réponse à tous s'ouvre pré-remplie dans Thunderbird](docs/demo.fr.gif)

</details>

*Étapes Thunderbird filmées en vrai, sur un compte de démonstration aux mails inventés ; Claude Code a été lancé à la main sur une copie du dossier exporté (voir État).*

## Utilisation

- **Hand to AI.** Clic droit sur un mail, consigne facultative, puis *Hand over*.
- **Un dossier par mail.** Tout le fil (`NN-message.txt`), ses pièces jointes et la consigne (`INSTRUCTIONS.md`) vont dans `claude-mail/<date>_<heure>_<sujet>/`, dans le dossier de téléchargement de Thunderbird.
- **Votre agent.** Claude Code par défaut ; tout agent en ligne de commande via `config.json`.
- **Pont de réponse.** `cli/tb_reply.py`, lancé par vous ou par votre agent quand votre consigne le mentionne, ouvre une fenêtre Répondre, Répondre à tous ou Transférer dans le fil, ou un nouveau message, texte et pièces jointes remplis. Rien n'est envoyé.

## Architecture

![Architecture : le module exporte le fil dans un dossier et appelle un hôte natif ponctuel qui lance l'agent ; l'agent lance tb_reply.py, qui dépose une commande JSON dans un dossier file lu par un hôte natif permanent, qui la passe au reply.js du module, qui ouvre la fenêtre de réponse](docs/architecture.svg)

<details><summary>Diagramme en français</summary>

![Architecture : le module exporte le fil dans un dossier et appelle un hôte natif ponctuel qui lance l'agent ; l'agent lance tb_reply.py, qui dépose une commande JSON dans un dossier file lu par un hôte natif permanent, qui la passe au reply.js du module, qui ouvre la fenêtre de réponse](docs/architecture.fr.svg)

</details>

## Installation

Thunderbird 115 ou plus, Python 3.8 ou plus, la commande de votre agent dans le PATH (par défaut `claude`).

```bash
git clone https://github.com/anthohunt/thunderbird-confier-a-claude.git && cd thunderbird-confier-a-claude
python3 install.py             # enregistre les deux hôtes natifs, construit extension/hand-to-ai.xpi
python3 tests/test_hosts.py    # facultatif : trois lignes OK, sans Thunderbird
python3 install.py --uninstall # retire les manifestes des hôtes, les lanceurs et le paquet
```

Dans Thunderbird : ☰ → Modules complémentaires et thèmes → ⚙ → *Déboguer des modules* → *Charger un module complémentaire temporaire…* → `extension/manifest.json` (jusqu'au prochain redémarrage), ou ⚙ → *Installer un module depuis un fichier…* → `extension/hand-to-ai.xpi` (non signé : mettre `xpinstall.signatures.required` à `false` dans l'éditeur de configuration, comme pour la démonstration, ou le signer comme module non listé).

<details>
<summary>Pont de réponse</summary>

```
python3 cli/tb_reply.py --ping
python3 cli/tb_reply.py --mode replyAll --subject "Quarterly report" --body-file body.html --attach report.pdf
python3 cli/tb_reply.py --mode reply --author alice --subject "Quarterly report" --body-file body.html
python3 cli/tb_reply.py --mode forward --subject "Quarterly report" --to bob@example.org --body-file body.html
python3 cli/tb_reply.py --mode new --to a@example.org --subject "Invoices" --body-file body.html --attach inv1.pdf inv2.pdf
```

`--subject` cherche le mail auquel répondre (le plus récent ; ajouter `--author` pour être sûr ; avec `new`, c'est le sujet lui-même), `--new-subject` le réécrit, `--body-file` est un fragment HTML placé au-dessus de la citation. La réponse est une ligne JSON : le mail trouvé, le sujet posé, les pièces jointes ajoutées. Thunderbird doit être ouvert. Les pièces jointes passent dans un seul message natif, limité à 1 Mo par Thunderbird : environ 750 Ko de fichiers par commande ; au-delà, la ligne de commande refuse avec un message clair.
</details>

<details>
<summary>Réglages</summary>

`~/.config/thunderbird-confier-a-claude/config.json` (Windows : `%APPDATA%\thunderbird-confier-a-claude\config.json`), ou le fichier nommé par `HAND_TO_AI_CONFIG`. Toutes les clés sont facultatives ; voir `config.example.json`.

| Clé | Par défaut | Rôle |
|---|---|---|
| `command` | `["claude"]` | Agent lancé dans le dossier du mail (programme et arguments). |
| `prompt_as_argument` | `true` | Ajoute la consigne en dernier argument ; elle est toujours aussi dans `INSTRUCTIONS.md`. |
| `terminal` | auto | Préfixe du terminal, par exemple `["gnome-terminal", "--"]`. |
| `prompt_file` | `host/prompt.md` | Modèle de consigne (`{{SUBJECT}} {{FROM}} {{DATE}} {{COUNT}} {{THREAD}} {{FOLDER}} {{INSTRUCTION}}`). |
| `queue_dir` | `<dossier de config>/queue` | Où la ligne de commande et l'hôte du pont échangent les commandes. Qui peut y écrire peut ouvrir des fenêtres de rédaction. |
</details>

## État

- **Vérifié le 17/11/2026** sous Windows 11 avec Thunderbird 159 : export au clic droit, fenêtre de consigne et pont de réponse (Répondre à tous, copie gardée, pièce jointe ajoutée) fonctionnent.
- **Terminal sous Windows.** À cette date, le terminal de l'agent n'apparaissait pas quand il était lancé depuis Thunderbird (Thunderbird arrête ce que lance son hôte natif). L'hôte le lance désormais hors du « job » de Thunderbird ; ce correctif reste à confirmer avec un vrai Thunderbird sous Windows.
- **Tests automatiques** (`python3 -m pytest`, `node --test tests/*.test.js`) : hôtes natifs et ligne de commande pilotés par un module simulé, sous Windows, Linux et macOS en intégration continue. Linux et macOS n'ont pas été essayés avec un vrai Thunderbird.
- **Fil** reconstitué par le sujet (Thunderbird n'a pas d'API de fil) : les mails de même sujet, dans tout dossier et tout compte, sont inclus ; coupé à 50 messages. Les pièces jointes de type `text/*` sont ignorées.
- **Confidentialité.** Un fil confié est écrit dans votre dossier de téléchargement et lu par votre agent et son fournisseur.
- **Injection de consigne.** Un mail reçu peut contenir des instructions visant l'agent. La consigne demande à l'agent de traiter les mails comme des données, sans garantie : lancez l'agent avec des permissions restreintes et ne confiez pas les mails d'expéditeurs douteux. Sous Windows, le lanceur ne contient jamais de texte venant du mail.
- **Licence.** Code Apache 2.0, textes CC BY 4.0.

---

**Anthony Hunt** · [ingevision.cloud](https://ingevision.cloud/?lang=fr&p=thunderbird-agent) · [LinkedIn](https://www.linkedin.com/in/anthony-hunt-3948a9196) · [GitHub](https://github.com/anthohunt)

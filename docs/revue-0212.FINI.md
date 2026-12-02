# Revue 02/12/2026 — thunderbird-confier-a-claude : FINI

- Branche : https://github.com/anthohunt/thunderbird-confier-a-claude/tree/revue-0212 (rien n'est fusionné dans `main`).
- CI verte sur le dernier commit de code (544193b), 4 jobs : pytest sous Linux, macOS et Windows, puis vérification et tests node du module. Run : https://github.com/anthohunt/thunderbird-confier-a-claude/actions/runs/46909507732
  Les commits qui ne touchent que `docs/` ne relancent pas la CI.
- Audit complet : `docs/audit-0212.md` (46 critiques).
- Tests : 14 tests pytest (13 sous Windows, où le test du lanceur POSIX est sauté) et 4 tests node, tous verts. La CI Windows a trouvé un vrai bug : les `.bat` étaient écrits avec CR CR LF. Il est corrigé.

## Base de travail
La branche `refonte` (README vitrine, GIF de démo filmé en vrai, schéma d'architecture, README français) n'avait jamais été fusionnée. Ses **fichiers** ont été repris dans `revue-0212` (commit 3353a77), mais **pas son historique**. Raison : les anciens commits de `refonte` contiennent des liens Google Drive retirés exprès (critique 24). Les images du GIF ont été vérifiées : compte de démonstration `example.org`, mails inventés, aucune donnée privée.

## Les 46 critiques

| # | Critique | État |
|---|---|---|
| 1 | README sans visuel ni démo | fait (GIF et schéma de `refonte`) ; ils seront sur `main` une fois la fusion validée par Anthony |
| 2 | `.claude/settings.json` publié (`bypassPermissions`, e-mail) | **à valider par Anthony** : ce fichier sert à cette session de revue. Il est laissé en place, mais ne pas fusionner le commit ea29684 dans `main` (ou supprimer le fichier et ajouter `.claude/` au `.gitignore` avant la fusion) |
| 3 | Lanceur Windows injectable par le sujet du mail | fait (`hand_to_ai.py` : le `.bat` ne contient plus de texte venant du mail ; testé en CI Windows) ; **à valider par Anthony** : un essai avec un vrai Thunderbird sous Windows |
| 4 | `install.py --help` lançait l'installation | fait (argparse, avec un test) |
| 5 | `git clone <this repository>` non copiable | fait |
| 6 | Tests cassés sous pytest | fait |
| 7 | Aucune CI | fait (run ci-dessus, badge dans le README) |
| 8 | Ni release ni tag, pas de .xpi signé | **à valider par Anthony** (geste ci-dessous) |
| 9 | Aucune plateforme à la fois testée et utilisée | fait pour la partie automatique (CI Windows, macOS et Linux, tests rendus portables) ; non fait pour l'essai réel sous Linux et macOS (pas de Thunderbird dans cet environnement) |
| 10 | Limite de 1 Mo des messages natifs | fait en partie : la ligne de commande refuse avec un message clair au-delà de la limite, testé et documenté ; non fait : le passage des pièces jointes par chemin ou par morceaux (il faut repenser le protocole et le tester avec un vrai Thunderbird) |
| 11 | Nommage incohérent (dépôt français, produit « Hand to AI ») | **à valider par Anthony** : renommage proposé ci-dessous ; les identifiants internes (hôtes, `claude-mail/`) ne sont pas changés, pour ne pas casser les installations existantes |
| 12 | Variable `TB_CONFIRMER_CONFIG` | fait (`HAND_TO_AI_CONFIG`, l'ancien nom reste lu ; testé) |
| 13 | Repli sur `folderRel` promis mais absent | fait (commentaire corrigé, erreur claire, testée) |
| 14 | Attente de téléchargement sans fin | fait (l'état est relu après la pose de l'écouteur, délai de 2 min) ; non testé dans Thunderbird |
| 15 | Fil reconstruit par sujet sur tous les comptes | non fait : il faut un vrai Thunderbird pour valider un filtrage par `References`. La limite est écrite dans la section *Status* |
| 16 | Injection de consigne non mentionnée | fait (`prompt.md` + section *Safety*) |
| 17 | `--attach` coupé sur les virgules | fait (testé avec `report, final.pdf`) |
| 18 | Clé de registre avec double antislash | fait |
| 19 | Permission `accountsRead` inutilisée | fait |
| 20 | Identifiant `@example.org` | **à valider par Anthony** : en changer casse les installations existantes ; proposition : `hand-to-ai@ingevision.cloud` |
| 21 | Version 3.0.0 sans tag ni CHANGELOG | fait (`CHANGELOG.md`) ; tag **à valider par Anthony** |
| 22 | Historique : un commit massif, messages FR/EN | non fait : on ne réécrit pas l'historique de `main` ; les nouveaux commits sont en anglais et atomiques |
| 23 | Branches divergentes | **à valider par Anthony** (fusion puis suppression, voir ci-dessous) |
| 24 | Liens Drive dans l'historique de `refonte` | fait pour cette branche (fichiers repris sans l'historique) ; **à valider par Anthony** : supprimer la branche `refonte` après la fusion |
| 25 | README contradictoire sur les plateformes | fait (tableau de compatibilité) |
| 26 | README peu lisible en 30 s, aucun chiffre | fait : accroche, « Why », démo en tête, arborescence réelle du dossier de la démo, installation courte ; non fait : des chiffres de résultat (aucune mesure dans le dépôt, rien n'a été inventé) |
| 27 | Pas de fichiers communautaires | fait en partie (`SECURITY.md`) ; non fait : CONTRIBUTING et modèles de ticket (peu utiles pour une vitrine d'un seul auteur) |
| 28 | Écart avec les dépôts comparables | fait en partie (démo, CI, badges, CHANGELOG, SECURITY) ; fiche addons.thunderbird.net **à valider par Anthony** |
| 29 | `og:image` du site pointe vers un autre projet | **à valider par Anthony** (geste de production ci-dessous) |
| 30 | La page du site perd le code inline | **à valider par Anthony** (geste de production) |
| 31 | La capture `img/thunderbird-agent.webp` n'est pas montrée | **à valider par Anthony** : la mettre sur la page du site ; pas ajoutée au README, qui a déjà le GIF et dont la capture porte une légende en français |
| 32 | « a mail » (franglais) | fait (README anglais et manifeste) |
| 33 | « (always works) » | fait |
| 34 | Blocs de code sans langage | fait |
| 35 | Désinstallation non documentée | fait |
| 36 | Fichier privé nommé dans `.gitignore` | fait |
| 37 | Installation liée au clone, hôtes aussi pour Firefox | non fait : `~/.mozilla/native-messaging-hosts` est aussi lu par Thunderbird sous Linux, et ce n'est pas vérifiable ici sans Thunderbird |
| 38 | Reconnexion toutes les 5 s, scrutation, log sans rotation | fait en partie (reconnexion de 5 s doublée jusqu'à 5 min) ; non fait : la rotation du log et la scrutation (impact faible) |
| 39 | Placeholders remplacés en chaîne, `open` sans `with` | fait (testé) |
| 40 | Config JSON invalide | fait en partie (l'erreur nomme le fichier, testé) ; non fait : la résolution des chemins relatifs de `prompt_file` |
| 41 | Dossier de file sans droits restreints | fait (0700) |
| 42 | Manifest V2, clé `applications` | fait (`browser_specific_settings`) ; non fait : le passage en MV3 (à tester dans Thunderbird) |
| 43 | `confide()` | fait (`handOver`) |
| 44 | Diacritiques invisibles dans la regex | fait |
| 45 | Ni lint ni format, tests compressés | fait en partie (tests réécrits, avec `tmp_path`) ; non fait : la configuration ruff et eslint |
| 46 | Licence des icônes ambiguë | **à valider par Anthony** : choisir CC BY 4.0 ou Apache-2.0 et l'écrire dans le README |

Autre correctif hors audit, **à valider sous Windows** : le « défaut connu » du README (le terminal de l'agent n'apparaît pas). L'hôte lance maintenant l'agent avec `CREATE_BREAKAWAY_FROM_JOB`, et relance sans ce drapeau si le job l'interdit.

## Réglages GitHub proposés (rien n'a été modifié)
- **Description** : `Thunderbird add-on: right-click an email to hand its thread to a command-line AI agent (Claude Code by default); the agent opens pre-filled replies you send yourself.`
- **Topics** : `thunderbird`, `thunderbird-addon`, `claude-code`, `ai-agent`, `native-messaging`, `email`, `python`, `webextension`
- **Site** : `https://ingevision.cloud/?lang=en&p=thunderbird-agent`
- **Nom du dépôt** (facultatif) : `hand-to-ai-thunderbird`. GitHub redirige l'ancien nom, mais il faudra alors mettre à jour les liens du README, du badge et du site.
- **Sécurité** : Settings → Code security → activer *Private vulnerability reporting*, auquel renvoie `SECURITY.md`.

## Gestes à valider par Anthony
1. Relire la branche, puis fusionner `revue-0212` dans `main` **sans** le commit ea29684 (`.claude/settings.json`), par exemple avec `git rebase --onto 54a61c1 ea29684 revue-0212` dans une copie locale, ou en supprimant le fichier dans un dernier commit avant la fusion.
2. Après la fusion : supprimer les branches `refonte` et `revue-0212`.
3. Release : `git tag v3.1.0 && git push origin v3.1.0`, puis créer une release GitHub avec les notes du CHANGELOG et le `.xpi`, signé de préférence (addons.thunderbird.net → *Submit a New Add-on* → *On your own* : non listé).
4. Essai réel sous Windows : vérifier que le terminal de l'agent s'ouvre bien depuis Thunderbird, et qu'un mail au sujet `Invoice " & calc.exe & "` ne lance rien.
5. Site ingevision.cloud (production, non modifié) : sur la page `thunderbird-agent`, mettre `og:image` à `https://ingevision.cloud/img/thunderbird-agent.webp`, garder les `<code>` dans le rendu de la fiche, et afficher la capture.

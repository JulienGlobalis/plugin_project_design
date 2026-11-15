# Skill `chatbot` v0.1 — plan d'implémentation

> Exécution : native, dans la session courante.

**Objectif :** livrer le skill `chatbot` 0.1, session de questions-réponses en
lecture seule sur la mémoire du projet (`_sources/` et `_project-design/`).

**Architecture :** un skill Markdown (`SKILL.md` + une référence de format),
découvert automatiquement par les manifestes Codex (`"skills": "./skills/"`) et
Claude Code ; aucun script, aucun changement de la machine d'état.

**Spec :** [design](../specs/2026-11-15-chatbot-design.md).

## Contraintes globales

- Nom exact `chatbot` ; statut `IMPLEMENTED — METHODOLOGY VERSION 0.1`.
- Format de réponse : `Réponse`, `Source`, `Question complémentaire`
  (EN : `Answer`, `Source`, `Follow-up question`), la troisième seulement si
  nécessaire.
- Lecture seule : aucun fichier écrit, ni état JSON.
- Aucune version de plugin, manifeste ou tag modifié (CHANGELOG `Unreleased`).

## Points de vigilance (non couverts par un test automatique)

1. Question hors corpus : réponse « Aucune information trouvée dans la mémoire
   du projet », jamais de connaissance générale présentée comme projet.
2. Livrable validé et source divergents : position du livrable, divergence
   citée avec ses deux sources.
3. Transcription non horodatée : citer le numéro de ligne.
4. Message ambigu (« ok », « merci », demande de modification) : demander si
   l'on sort de la session.
5. Corpus vide : signaler et sortir sans rien créer.

Chaque point figure dans le `SKILL.md` et dans la recette manuelle.

## Tâche 1 — Skill et test de contrat

**Fichiers :** créer `plugins/project-design/skills/chatbot/SKILL.md`,
`plugins/project-design/skills/chatbot/references/answer-format.md`,
`development/tests/tools/test_chatbot_contract.py`.

- [ ] Écrire `test_chatbot_contract.py` : nom et statut ; lien vers
  `references/answer-format.md` ; trois intitulés FR et EN ; corpus
  `_sources/` et `_project-design/` ; règle de lecture seule ; question
  d'ouverture « Quelle est ta question sur le projet ? » ; question de sortie
  « Sortons-nous de la session de questions ? » ; phrase « Aucune information
  trouvée dans la mémoire du projet » ; citation de réunion `hh:mm:ss` et
  numéro de ligne.
- [ ] Lancer : échec attendu (fichiers absents).
- [ ] Écrire le skill et la référence.
- [ ] Lancer `python3 -m unittest discover -s development/tests/tools` : tout
  passe.

## Tâche 2 — Documentation et recette

**Fichiers :** `README.md` (EN et FR), `plugins/project-design/README.md`,
`development/documentation/USER_GUIDE.md`,
`development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md` (dix skills),
`development/SPEC.md:190`, `development/tests/manual/chatbot.md`,
`CHANGELOG.md`, `development/PROJECT_CONTEXT.md`.

- [ ] Ajouter `chatbot` aux tableaux de skills, aux prompts d'exemple et à
  l'arborescence ; passer « nine » à « ten ».
- [ ] Recette manuelle : cas couvrant les cinq points de vigilance.
- [ ] Vérifier les liens du bundle et relancer les tests.

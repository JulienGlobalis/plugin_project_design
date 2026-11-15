# Design — skill `chatbot` (mémoire du projet)

Date : 2026-11-15 — statut : proposé, en attente d'approbation.

## Intention

Faire du dépôt d'un projet qui utilise `project-design` la mémoire de ce
projet : on peut y poser n'importe quelle question et obtenir une réponse
sourcée, sans relire soi-même les documents ni les comptes rendus.

## Approches considérées

| Approche | Compromis | Retenue |
| --- | --- | --- |
| Skill de questions-réponses dans le plugin | Codex et Claude Code, rien à héberger, relit les fichiers à chaque question | **Oui** |
| Agent Claude Code dédié (`agents/`) | Contexte isolé, mais indisponible dans Codex | Non : l'exigence « Codex et Claude » impose un skill |
| Serveur MCP avec index de recherche | Gros volumes et citations précises, mais code, dépendances et hébergement | Non, à reconsidérer si l'usage sort du dépôt |

L'utilisateur parle d'« agent » : il est livré sous forme de skill, seule
forme commune à Codex et Claude Code.

## Comportement

- **Nom :** `chatbot`. Appel explicite : `/project-design:chatbot` dans
  Claude Code, mention du skill dans Codex.
- **Ouverture :** présentation en deux lignes (ce qu'il lit, aucun livrable
  produit), vérification de la présence de `_project-design/` ou `_sources/`.
  Si les deux sont absents, il le signale et sort. Sinon il demande : « Quelle
  est ta question sur le projet ? »
- **Corpus lu :** tous les documents sources de `_sources/` (toute
  l'arborescence, dont transcriptions et comptes rendus de réunion) et tous
  les livrables générés par les skills sous `_project-design/` (Canvas,
  Functional Design, backlog, documents).
- **Format de chaque réponse :**
  1. **Réponse** — concise ; position courante d'un livrable validé en
     priorité, divergence avec une source signalée si elle existe ; si rien
     n'est trouvé : « Aucune information trouvée dans la mémoire du projet. »
  2. **Source** — une puce par source : document (nom court, §, page, feuille
     ou ligne) ; réunion (nom ou objet, date, minute `hh:mm:ss` si la
     transcription est horodatée, sinon numéro de ligne) ; livrable (fichier,
     section, `(question N)`).
  3. **Question complémentaire** — uniquement si la question est ambiguë, la
     réponse partielle ou contradictoire, ou introuvable.
- **Session :** après chaque réponse, il attend la question suivante. La
  session se termine quand l'utilisateur indique que c'est terminé. Si un
  message semble être autre chose qu'une question sur le projet (demande de
  modification, autre tâche) ou si le doute existe, il demande : « Sortons-nous
  de la session de questions ? »
- **Lecture seule :** il n'écrit, ne modifie ni ne crée aucun fichier, ni
  l'état JSON. Une information à consigner est renvoyée vers `project-framing`
  ou `functional-design` après la session.
- **Langue :** celle de la question.

## Non-objectifs

Pas d'index, de MCP, de script de conversion des transcriptions, de journal
des réponses, d'injection dans le `CLAUDE.md` ou `AGENTS.md` du projet cible,
ni de lien avec la machine d'état guidée.

## Points laissés au constructeur

- Lecture des PDF, Word et tableurs selon les règles d'extraction déjà
  appliquées par `project-framing` (contrôle de qualité, OCR si nécessaire).
- Mise à jour des documents qui comptent « neuf skills » (README, guide
  utilisateur, vue d'architecture, contexte), test de contrat, recette
  manuelle `development/tests/manual/chatbot.md` et CHANGELOG `Unreleased`.
- `_sources/` reste exclu de Git : la mémoire complète n'existe que sur la
  machine qui détient les sources ; à rappeler dans le guide utilisateur.

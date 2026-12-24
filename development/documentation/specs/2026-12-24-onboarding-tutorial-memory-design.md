# Design — Didacticiel d'accueil et mémoire automatique

Date : 2026-12-24 — statut : à valider par l'utilisateur.

Second de deux chantiers successifs. Il passe après le premier
([formats et report des modifications](2026-12-24-document-formats-propagation-design.md),
plugin 2.1.0), lui-même après la 2.0.0
([arborescence et `meeting`](2026-12-23-source-folders-meeting-design.md)).
Le plan sera écrit sur le code obtenu après ces deux chantiers.

## Intention

Au lancement, l'utilisateur doit comprendre en quelques lignes ce que fait le
plugin, ce qu'il va créer dans son projet, ce qu'il peut faire ensuite et par
où commencer. La mémoire du projet doit se tenir à jour d'elle-même, dans le
dépôt, pour que n'importe quel membre de l'équipe la récupère par Git, sans
rien dépendre de la mémoire locale de Claude Code ou de Codex
(`~/.claude`, `~/.codex`).

## Objectifs, non-objectifs, anti-objectifs

Objectifs :

- texte d'accueil dans la langue de l'utilisateur, puis la question
  « Initier le projet ? Oui / Non » (section 2) ;
- sur « Oui », initialisation complète en une fois, mémoire comprise
  (section 3) ;
- conduite claire quand le dossier du projet n'est pas vide (section 4) ;
- présentation des skills et recommandation de la première étape
  (section 5) ;
- étape suivante proposée en fin d'étape (section 6) ;
- mémoire tenue automatiquement par le plugin (section 7).

Non-objectifs :

- orchestration complète des étapes par la machine d'état (le parcours guidé
  route toujours le cadrage seulement ; les autres skills restent appelés
  directement) ;
- skill `help` séparé : écarté, l'accueil et la ligne d'étape suivante
  suffisent pour l'instant ;
- modèles de documents fournis par l'utilisateur (plus tard).

Anti-objectifs :

- un fichier ou un dossier créé avant le « Oui », ou après un « Non » ;
- un texte d'accueil qui annonce ce que le plugin ne fait pas réellement ;
- une proposition d'étape suivante à chaque message (lassant) ;
- une décision inscrite au registre sans que l'utilisateur l'ait vue et
  validée ;
- une écriture dans `~/.claude` ou `~/.codex`.

## Approches

- **Où placer l'aide.** (a) Skill `help` séparé, en lecture seule : écarté
  par l'utilisateur au profit d'un accueil plus clair. (b) **Retenu :**
  l'accueil de `project-design` et une ligne d'étape suivante en fin
  d'étape.
- **Automatisation de la mémoire.** (A) Tout automatique : rejeté, une
  décision mal formulée entrerait au registre sans relecture. (C) Une
  validation dédiée par écriture, comme aujourd'hui : rejeté, trop de
  questions. (B) **Retenu :** journal écrit seul ; décisions et faits à
  mémoriser montrés dans le message de validation de l'étape et enregistrés
  par le même « oui ».

## Conception

### 1. Langue et ton

Tous les messages du plugin sont dans la langue de l'utilisateur, déduite de
ses messages ; en anglais quand elle ne peut pas être déduite (par exemple un
appel de skill sans autre texte). En français, le plugin tutoie
l'utilisateur. Les noms de dossiers restent en anglais (règle 2.0.0).

### 2. Texte d'accueil et question

Avant toute écriture, `project-design` vérifie en lecture seule l'état du
dossier (section 4). Sur un projet sans `.project-design/`, il affiche un
texte court qui dit, sans rien promettre de plus que ce qui existe :

- ce que fait le plugin : cadrer et spécifier un projet applicatif — Project
  Canvas (carte d'identité du projet), conception fonctionnelle, backlog —
  jusqu'aux documents à transmettre ;
- ce qui sera créé :
  - `sources/` : les documents d'entrée de l'utilisateur, rangés dans
    `init`, `meeting`, `other` ; le plugin ne fait que les lire ;
  - `documents/` : les livrables, toujours à jour en Markdown, plus les
    formats choisis à chaque étape (2.1.0) ;
  - `.project-design/` (dossier caché) : la mémoire du projet — copies
    Markdown des sources, fichiers de travail, décisions et journal des
    sessions ; versionnée avec le projet, elle se partage par Git (commit et
    push par l'utilisateur ; le plugin ne commite jamais), ce qui permet à
    un autre membre de l'équipe de reprendre là où l'utilisateur s'est
    arrêté ;
  - un bloc délimité dans `CLAUDE.md` et `AGENTS.md` qui charge cette
    mémoire (fichiers créés s'ils manquent) ;
- la garantie : rien n'est jamais supprimé ni écrasé.

Puis la question « Initier le projet ? » avec deux choix, Oui et Non. Le
composant de choix natif est utilisé quand la plateforme en offre un (par
exemple dans Claude Code) ; sinon la question est posée en texte. Un
« Oui » explicite est exigé : le silence ou une réponse ambiguë ne vaut pas
accord.

- **Non :** rien n'est créé ; le plugin dit en une phrase comment revenir
  plus tard.
- **Oui :** section 3.

Un projet qui a déjà `.project-design/` n'a pas d'accueil : reprise par
`status` et `next_action`, comme aujourd'hui.

### 3. Initialisation sur « Oui »

Le seul « Oui » couvre, dans cet ordre :

1. `workflow.py start --confirmed` (arborescence 2.0.0 : `.project-design/`,
   `sources/` et ses trois dossiers, `documents/`, état du parcours) ;
2. `project_memory.py init-memory` dans la langue de l'utilisateur, avec
   `--create-claude-md` et `--create-agents-md` quand ces fichiers manquent
   (l'accueil l'a annoncé) ; un bloc existant modifié à la main reste
   signalé, jamais écrasé (règle actuelle) ;
3. le compte rendu : ce qui a été créé, ce qui existait déjà et a été
   réutilisé, puis les situations de la section 4 à traiter.

Le bloc géré de `CLAUDE.md` et `AGENTS.md` reçoit une ligne qui dit où vivent
les faits du projet partagés avec l'équipe, dans la mémoire du dépôt, et que
la mémoire locale de Claude Code ou de Codex continue de fonctionner comme
d'habitude. Elle n'autorise aucune écriture dans la mémoire du dépôt hors des
règles de la section 7 : un fait appris en conversation est proposé à la
prochaine validation, jamais écrit sur-le-champ.

**Appel direct d'un autre skill.** Quand `project-framing`,
`functional-design`, `product-backlog` ou `meeting` est appelé sur un
projet sans `.project-design/`, il affiche le même accueil et fait la même
initialisation sur « Oui » (texte et étapes partagés, définis une seule
fois), au lieu de son ancien accord propre qui ne couvrait pas la mémoire.

**Projet existant sans mémoire** (créé en 2.0.0 ou 2.1.0, migré depuis la
1.0.0, ou mémoire refusée) : à la première fin d'étape de la conversation,
le skill explique que la mémoire se tient seule et demande s'il peut la
créer, avec les blocs de `CLAUDE.md` et `AGENTS.md`. Sur refus, aucune
entrée n'est écrite et la question revient une fois par conversation au
plus. Un bloc géré existant sans la nouvelle ligne est mis à jour de la même
façon, sur accord (`--replace-blocks`), et seulement s'il n'a pas été
modifié à la main ; sinon il est signalé.

**Langue de la mémoire :** celle des livrables, comme aujourd'hui (français
ou anglais) ; dans une autre langue, la mémoire est créée en anglais et le
plugin le dit (aucun repli silencieux).

### 4. Dossier du projet non vide

| Situation constatée | Conduite |
| --- | --- |
| `.project-design/` existe | Pas d'accueil : reprise (`status`, `next_action`) |
| Ancien projet 1.0.0 (`_project-design/`) | Proposition de migration (2.0.0), à la place de l'accueil |
| `sources/` ou `documents/` existe, non vide, sans être du plugin | L'accueil le signale ; le « Oui » ne vaut pas accord pour l'utiliser : la question dédiée de la 2.0.0 est posée après |
| Documents en vrac dans le projet | Après l'initialisation : proposition de les ranger dans `sources/init` (`source_intake.py find-candidates`, déplacement sur accord) |
| Mémoire faite à la main (`CLAUDE.md`, notes, imports) | Après l'initialisation : proposition de reprise (`project_memory.py scan-legacy`) |

Chaque proposition dit ce que l'utilisateur devrait faire et pourquoi ;
rien n'est déplacé ni repris sans accord.

### 5. Présentation des skills

Après l'initialisation (et le traitement éventuel de la section 4), un
message court :

1. **`project-framing`** — le Project Canvas, carte d'identité du projet qui
   en définit les contours. Recommandé pour commencer : déposer la
   documentation initiale dans `sources/init`.
2. **`functional-design`** — les user stories de chaque EPIC, détaillées.
3. **`product-backlog`** — structuration et estimation du backlog.

En parallèle :

- **`meeting`** — ranger les documents d'une réunion ;
- **`chatbot`** — poser des questions sur le projet ;
- **`project-memory`** — présenter la mémoire à un nouveau membre de
  l'équipe, la consolider ou la reprendre ; elle se tient à jour seule.

Les skills `document-*` ne sont pas présentés : le plugin les lance
lui-même. Une ligne rappelle que l'utilisateur peut demander à tout moment
« où en est-on ? ».

### 6. Étape suivante

À la fin d'une étape ou d'une livraison (Canvas approuvé, conception
fonctionnelle livrée, backlog livré, réunion rangée…), le skill termine par
une ligne « Prochaine étape conseillée » avec le prompt à taper, et au plus
deux autres options. Jamais à chaque message : le hook de la 2.0.0 ne parle
que lorsqu'il y a un écart.

La recommandation s'appuie sur l'état constaté, calculé par un script en
lecture seule qui couvre tous les livrables, pas seulement le cadrage :
artefacts présents, Canvas approuvé et figé ou non, questions et « Points en
attente » restants, étape de rédaction en cours, backlog repris ou non par
`product-backlog`, sources non indexées, documents en retard ou modifiés,
mémoire en place. Chaque recommandation cite le fait qui la justifie. Le
même script répond à « où en est-on ? ».

### 7. Mémoire automatique

Le plugin tient la mémoire avec `project_memory.py apply`, sans que
l'utilisateur appelle `project-memory`.

- **Étape validée :** un point d'accord qui existe déjà, sans nouvelle
  question : clôture d'un lot de questions et d'une itération de cadrage,
  approbation du Canvas, accord de fin de chaque étape de rédaction de la
  conception fonctionnelle (mode étape par étape) ou de la rédaction
  complète, livraison de la conception fonctionnelle ou du backlog
  (l'utilisateur dit qu'elle est validée ou livrée, ce qui déclenche déjà la
  question de version), réunion rangée par `meeting`.
- **Journal :** à chaque étape validée des skills `project-design`,
  `project-framing`, `functional-design`, `product-backlog` et `meeting`,
  une entrée est ajoutée au journal du jour de l'auteur, sans question. Le
  message de fin dit en une ligne ce qui a été noté.
- **Décisions et faits à mémoriser :** le message qui demande l'accord de
  l'étape les liste, avec les propositions habituelles du skill ; le même
  « oui » les enregistre. Une décision refusée ou corrigée par
  l'utilisateur est écrite telle qu'il l'a validée, ou pas du tout. Aucune
  question de validation n'est ajoutée pour cela.
- **Hors étapes validées :** rien n'est écrit automatiquement ; une
  décision apparue en conversation est proposée à la prochaine validation.
- `chatbot` reste en lecture seule et ne déclenche aucune écriture ; les
  skills `document-*` n'écrivent pas dans la mémoire.
- Les règles actuelles restent : mémoire uniquement dans
  `.project-design/memory/`, jamais dans `~/.claude` ni `~/.codex`
  (`memory_guard.py`) ; registre jamais effacé ; consolidation proposée au
  seuil ; `plugin.lock` respecté.

### 8. Versions et documentation

- Plugin `2.2.0`. Méthodologies incrémentées : `project-design`,
  `project-framing`, `functional-design`, `product-backlog`, `meeting`,
  `project-memory`.
- Guide utilisateur, README (EN/FR), vue d'architecture, CHANGELOG,
  `PROJECT_CONTEXT.md`, recettes manuelles.
- Tests : aucune écriture avant « Oui » ni après « Non » ; « Oui » qui crée
  arborescence, mémoire et blocs ; les cinq situations de la section 4 ;
  script d'état sur chaque combinaison de livrables ; entrée de journal
  écrite en fin d'étape ; décision écrite seulement avec la validation de
  l'étape ; aucune écriture hors du dépôt.
- Rejeu ciblé court : accueil en français et en anglais, refus, projet non
  vide, première étape recommandée, fin d'étape avec journal et décision.

## Décisions validées par l'utilisateur (2026-12-24)

- Texte d'accueil suivi de « Initier le projet ? Oui / Non » ; « Non » ne
  crée rien ; « Oui » initialise tout ; dossier non vide : dire quoi faire.
- Langue de l'utilisateur, anglais par défaut ; tutoiement en français.
- Ordre présenté : `project-framing`, puis `functional-design`, puis
  `product-backlog` ; en parallèle `meeting`, `chatbot`, `project-memory`.
- `document-*` utilisés par le plugin seulement, non présentés.
- Étape suivante proposée en fin d'étape, pas à chaque message.
- Mémoire gérée automatiquement par `project-design` dans le dépôt, option
  B : journal automatique, décisions validées avec l'étape.

## Choix du concepteur

- Le « Oui » d'accueil couvre la mémoire et les blocs `CLAUDE.md` /
  `AGENTS.md`, puisque l'accueil les annonce ; il ne couvre pas l'usage d'un
  `sources/` ou `documents/` préexistant, qui garde sa question dédiée.
- La recommandation d'étape suivante vient d'un script en lecture seule,
  pour qu'elle ne change pas d'une conversation à l'autre.
- `project-memory` reste présenté pour l'accueil d'un nouveau membre, la
  consolidation et la reprise.
- Une « étape validée » est un point d'accord existant ; les décisions s'y
  ajoutent sans nouvelle question, et le journal reçoit une entrée par
  étape validée (section 7).
- Un skill appelé directement sur un projet vierge affiche le même accueil
  et fait la même initialisation (section 3).
- Projet existant sans mémoire, ou bloc géré sans la nouvelle ligne : une
  proposition par conversation au plus, jamais d'écriture dans `CLAUDE.md`
  ou `AGENTS.md` sans accord (section 3).
- La ligne ajoutée au bloc géré dit où vivent les faits du projet, sans
  autoriser d'écriture hors des étapes validées (section 3).
- Langue de la mémoire : celle des livrables ; anglais annoncé dans une
  autre langue (section 3).

## Laissé au constructeur

- texte exact des messages, dans la langue de l'utilisateur ;
- script d'état : extension de `workflow.py status` ou nouveau script ;
- forme exacte des entrées de journal et du plan JSON passé à `apply` ;
- détection du composant de choix natif selon la plateforme.

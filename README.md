# Globalis Project Design

[English](#english) · [Français](#français)

---

## English

Globalis marketplace providing the `project-design` plugin for Codex and
Claude Code.

The plugin structures the design of application and software projects:
framing with a Project Canvas, a living Functional Design, then documentary
restitution in Markdown, Microsoft Word, or Google Docs. Its `chatbot` skill
turns the repository into the project memory: ask any question and get a
sourced answer. Its `project-memory` skill keeps a memory shared through Git
between project managers (context, decisions, journal), alongside the native
memory of Claude Code and Codex. It keeps project
knowledge separate from its formatting, creates nothing without explicit
consent, and stores all its deliverables under `_project-design/` at the root
of the target project.

### Contents

- [Installation](#installation)
- [Update and removal](#update-and-removal)
- [Usage](#usage)
- [Available skills](#available-skills)
- [What the plugin writes in a project](#what-the-plugin-writes-in-a-project)
- [Resuming and next steps](#resuming-and-next-steps)
- [Verification commands](#verification-commands)
- [Repository structure](#repository-structure)
- [Maintainer validation](#maintainer-validation)

### Installation

The GitLab repository is private: installing directly from GitLab requires
valid access to the `globalis-ms` group and an SSH key registered on GitLab.

For non-technical users in a ChatGPT/Codex workspace, an administrator can
install this plugin and publish it to the workspace for selected roles. Users
then install it from the graphical plugin directory.

The marketplace and the plugin are both named `project-design`, so the
installation identifier is `project-design@project-design`.

**Claude Code**

```bash
claude plugin marketplace add git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git
claude plugin install project-design@project-design
```

The same can be done from `/plugin` or from the Claude Code Desktop plugin
browser. Restart Claude Code before first use.

**Codex**

```bash
codex plugin marketplace add git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git
codex plugin add project-design@project-design
```

The plugin can also be installed from the application's plugin directory.
Start a new conversation before first use.

### Update and removal

| Action | Claude Code | Codex |
|---|---|---|
| Update | `claude plugin marketplace update project-design` then `claude plugin update project-design@project-design` | `codex plugin marketplace upgrade project-design` then `codex plugin add project-design@project-design` |
| Check installed version | `claude plugin list` | `codex plugin list` |
| Uninstall | `claude plugin uninstall project-design@project-design` | `codex plugin remove project-design@project-design` |
| Remove the marketplace | `claude plugin marketplace remove project-design` | `codex plugin marketplace remove project-design` |

Refresh the marketplace before updating the plugin, otherwise the former copy
stays installed. Restart Claude Code or start a new Codex conversation after
an update.

### Usage

#### Running a skill

| Assistant | Invocation |
|---|---|
| Claude Code | `/project-design:<skill>`, for example `/project-design:project-design` or `/project-design:project-framing` |
| Codex | Name the skill in the request, for example `Use project-design for /path/to/my-project.` |

The skills also trigger on a natural request, such as "frame my project".
Start the assistant from the root of the target project.

#### Complete walkthrough

The guided workflow is launched once with `project-design`; the following
steps are plain answers in the same conversation. Commands are given for
Claude Code; in Codex, name the skill in the sentence instead
(`Use project-design for …`).

**Step 1 — Start and consent**

- Command: `/project-design:project-design`
- Example prompt:

  ```text
  /project-design:project-design Guide the specification of the application
  in /path/to/my-project.
  ```

- The plugin presents the skills and the folders it will create, then asks:
  "Do you agree to use the plugin for this project?"
- Your answer: `Yes, I agree.` A refusal creates nothing.
- Result: `_project-design/`, `_project-design/documents/`, and an empty
  `_sources/` folder (when missing) are created. `_sources/` belongs to you:
  the plugin only reads it and adds no `.gitignore` rule.

**Step 2 — Stage**

- Question: "Which stage should be run?" `project-framing` is proposed by
  default, the only stage routed by the guided workflow.
- Your answer: `Start with framing.`

**Step 3 — Delivery format**

- The Markdown Canvas is always produced.
- Question: "Do you also want a Word or Google Docs document?" If yes: "Which
  template: a local file, a Drive link, or the default structure?"
- Example answers: `Markdown only.` or
  `Also a Word document, with the default structure.`

**Step 4 — Sources and technical foundation**

- The plugin invites you to drop or copy documents yourself anywhere in
  `_sources/`, organized as you wish in subdirectories, to provide links, or
  to describe the project in the conversation. It then runs `sync-sources`,
  which indexes the files and keeps Markdown copies of them under
  `_project-design/sources/`, and gives you its summary.
- Question asked in the same message: "Is a technical foundation imposed or
  already chosen? Must it prepare future evolutions, for example other
  channels or other applications?"
- Example answer:

  ```text
  I dropped the brief and the legacy user manual into _sources/.
  The manual defines the scope to take over. No technical foundation is
  imposed, but the tool must later open to a mobile application.
  ```

- Optional opt-out: `Keep my sources at their original location.`

**Step 5 — Analysis and first Canvas**

- No input is needed. The plugin reads every source completely and writes
  `_project-design/project-canvas.md`: document header (title, subtitle,
  version, reference documents, version history), preamble, list of parts, then
  ten numbered sections; the module list, the MVP and Outside MVP (with
  Profile, Source, and Verified columns), Risks, Decisions, and Questions are
  tables, and every element cites its source.
- The delivery message lists how each source was read, flags any unread
  source, and states which Risk solutions are proposals awaiting validation.

**Step 6 — Question batches**

- The plugin presents every necessary decision question, numbered, with
  options, consequences, and a recommendation.
- Example answer:

  ```text
  1: online reservation is in the MVP. 2: loans last 14 days.
  I defer question 5.
  ```

- Unanswered questions show `To be provided`; answered ones keep their number
  and answer. New questions found during a pending batch are proposed as
  candidates for the next batch. Batches continue until the Canvas is ready.

**Step 7 — Canvas approval**

- The plugin links the Canvas, summarizes the changes and remaining blockers,
  then asks: "Do you approve the Canvas, or do you want another iteration?"
- Example answers: `I approve the Canvas.` or
  `Another iteration: clarify the scope of the notifications module.`

**Step 8 — Final document (only if requested in step 3)**

- No input is needed: `document-project-canvas` is called automatically and
  produces `_project-design/documents/project-canvas.docx` or a native Google
  Docs link, then verifies it.
- To produce or redo the document outside the guided run:

  ```text
  /project-design:document-project-canvas Turn the validated Canvas into a
  professional Word document with the default structure.
  ```

**Step 9 — Next stage: Functional Design**

- The guided workflow ends after framing and recommends the next action.
  `functional-design` is not routed by the workflow: call it directly.

  ```text
  /project-design:functional-design Build the Functional Design from the
  validated _project-design/project-canvas.md, without technical architecture.
  ```

- First questions: "Do you want to freeze the Canvas?" (recommended once the
  client has validated it; a frozen Canvas no longer changes unless you
  expressly ask), then the backlog scales: effort in ideal days or story
  points, value in MoSCoW or T-shirt size (XS to XL), priority as an integer
  (1 to 5 by default, or up to the bound you give; 1 is the highest) or T-shirt size,
  and the drafting mode: complete document, or step by step (users and
  rights, backlog and 2.1, processes, global rules, detailed specifications),
  with your review and the skill's remarks after each step.
- Output: `_project-design/functional-design.md`, whose 2.1 lists each module
  with all its features, and `_project-design/product-backlog.md`, with an MVP
  part and an Outside MVP part created from the Canvas rows, and empty Effort,
  Value, and Priority columns, labelled with your scales, that you fill. Both
  files stay synchronized.
- Restitution: `/project-design:document-functional-design` produces the
  functional specifications in Markdown, `_project-design/documents/functional-design.md`,
  a copy of the whole artefact under its document header.

**Step 3: structure and estimate the backlog**

  ```text
  /project-design:product-backlog Take over the backlog seeded by
  functional-design and structure it into EPICs and user stories.
  ```

- First questions, in one block with a recommendation each: orientation (one
  row per EPIC for costing, or one row per user story for sprints), columns,
  scope (MVP only or MVP and Outside MVP), restitution views, the client
  document that expresses the initial need, and how to mark gaps with it. The
  scales of the seeded file are reused.
- Output: `_project-design/product-backlog.md`, managed by `product-backlog`
  from then on: user stories traced to their features and sources, an
  « Estimation par EPIC » table with proposed story points, and your Effort,
  Value, and Priority values kept. `functional-design` then updates only its
  inventory 2.1.
- Restitution: `/project-design:document-product-backlog` renders the
  detailed view, the view by EPIC, or the client version in Markdown, Google
  Sheets, Excel, Word, or Google Docs.

**Resuming in a new conversation**

```text
/project-design:project-design Resume the workflow in /path/to/my-project.
```

The plugin reads the recorded step and continues exactly there; pending
questions are presented again without duplication.

#### Which command for which need

| Need | Command (Claude Code) |
|---|---|
| Start or resume the guided workflow | `/project-design:project-design` |
| Frame a project directly, outside the guided workflow | `/project-design:project-framing` |
| Build or update the Functional Design | `/project-design:functional-design` |
| Produce the Canvas document (Markdown, Word, Google Docs) | `/project-design:document-project-canvas` |
| Structure, estimate, or resynchronize the backlog | `/project-design:product-backlog` |
| Produce the backlog views (Markdown, Google Sheets, Excel, Word, Google Docs) | `/project-design:document-product-backlog` |
| Produce the functional specifications (Markdown) | `/project-design:document-functional-design` |
| Ask questions about the project (sourced answers, read-only) | `/project-design:chatbot` |
| Set up, log, consolidate, or recover the shared project memory; onboard a newcomer | `/project-design:project-memory` |
| Check a placeholder (`technical-design`, `document-technical-design`) | `/project-design:<skill>` — it describes its planned coverage and creates nothing |

#### Typical requests

Commands below are for Claude Code. In Codex, drop the `/project-design:<skill>`
prefix and name the skill in the sentence. Requests may be written in any
language.

| Goal | Command |
|---|---|
| Start the guided workflow | `/project-design:project-design Guide the specification of the application in /path/to/my-project. Ask for my consent before creating _project-design/.` |
| Resume after a conversation change | `/project-design:project-design Resume the workflow in /path/to/my-project from the recorded next action.` |
| Frame directly from sources | `/project-design:project-framing Build a Project Canvas in English from docs/brief.md and docs/workshop-notes.md for /path/to/my-project.` |
| Create the Functional Design | `/project-design:functional-design Build the Functional Design from the validated _project-design/project-canvas.md, with stable identifiers and the synchronized Product Backlog, without technical architecture.` |
| Produce the Word document of the Canvas | `/project-design:document-project-canvas Turn the validated Canvas into a professional Word document with the default structure and verify it before delivery.` |
| Take over the backlog | `/project-design:product-backlog Take over _project-design/product-backlog.md, one row per user story, MVP and Outside MVP, and propose story points per EPIC.` |
| Produce the backlog in Excel | `/project-design:document-product-backlog Produce the detailed view, the view by EPIC, and the client version in Excel and verify the file before delivery.` |
| Question the project memory | `/project-design:chatbot` then ask questions one after another; say "done" to end the session |
| Set up the shared project memory | `/project-design:project-memory Initialize the project memory in /path/to/my-project and show me the CLAUDE.md and AGENTS.md blocks before writing.` |
| Log the session | `/project-design:project-memory Log this session: propose the journal entries and decisions, I will validate them.` |
| Join a project | `/project-design:project-memory Onboard me: state of the project, last decisions, last journals, plugin version, and Git state.` |
| Check a placeholder | `/project-design:technical-design Check this skill. If it is still a placeholder, describe its planned coverage and generate nothing.` |

The more the request says (sources, language, format, decisions already
made), the fewer questions the plugin asks.

### Available skills

| Skill | Status | Role | Deliverable |
|---|---|---|---|
| `project-design` | Implemented | Guided entry: consent, initialization, stage choice, resumption across conversations | `_project-design/project-design-state.json` (control state only) |
| `project-framing` | Implemented | Step 1: framing and ten-section Project Canvas | `_project-design/project-canvas.md` |
| `functional-design` | Implemented | Step 2: living Functional Design and synchronized Product Backlog from a validated Canvas | `_project-design/functional-design.md`, `_project-design/product-backlog.md` |
| `document-project-canvas` | Implemented | Documentary restitution of the validated Canvas | `_project-design/documents/`, `.docx`, or Google Docs link |
| `chatbot` | Implemented | Read-only question session on the project memory (`_sources/` and `_project-design/`): answer, sources, follow-up question when unclear | None (answers in the conversation) |
| `project-memory` | Implemented | Shared project memory versioned with the project, complementary to the native memory of Claude Code and Codex: context, decision register, per-author journal; initialization, session logging, consolidation, onboarding, recovery | `_project-design/memory/`, `_project-design/plugin.lock`, delimited blocks in `CLAUDE.md` and `AGENTS.md` |
| `technical-design` | Placeholder | Future technical design | None |
| `product-backlog` | Implemented | Step 3: takeover, EPICs, user stories, and proposed estimation of the backlog | `_project-design/product-backlog.md` |
| `document-functional-design` | Implemented | Functional specifications in Markdown, the whole Functional Design under its header | `_project-design/documents/functional-design.md` |
| `document-technical-design` | Placeholder | Future technical specifications | None |
| `document-product-backlog` | Implemented | Backlog views in Markdown, Google Sheets, Excel, Word, or Google Docs | `_project-design/documents/product-backlog.md`, `.xlsx`, `.docx`, or a Google link |

A placeholder announces its status and planned inputs and outputs but creates
no file. Each specialized skill stays directly callable.

### What the plugin writes in a project

Only after consent, and only what was requested:

| File | Purpose |
|---|---|
| `_project-design/project-design-state.json` | Guided workflow control state: phase, choices, counters, history; never business content |
| `_project-design/project-canvas.md` | Project Canvas: current validated position of the project |
| `_project-design/project-canvas-audit.md` | Traceability audit, only when explicitly requested |
| `_project-design/functional-design.md` | Living Functional Design, when the skill is called |
| `_project-design/product-backlog.md` | Backlog seeded from the Canvas by `functional-design`, then managed by `product-backlog` (EPICs, user stories, proposed estimation); Effort, Value, and Priority filled by the user |
| `_project-design/documents/` | Final documents, for example `project-canvas.docx` |
| `_sources/` (free organization) | Your source documents; the plugin only reads them; originals stay authoritative |
| `_project-design/sources/` (`index.json`, `index.md`, `md/`) | Source index and Markdown copies written by `sync-sources`; read first by the skills, never edited by hand; PDF conversion needs `pypdf` |
| `_project-design/memory/` (`memoire.md`, `decisions.md`, `journal/`) | Shared project memory, written by `project-memory` only after your validation; one journal file per day and per author |
| `_project-design/plugin.lock` | Minimum plugin version required by the project; an older workstation gets an alert |
| Delimited block in `CLAUDE.md` and `AGENTS.md` | Loads the project memory at startup (Claude Code import, Codex reading instruction); the rest of the files is never rewritten |

The project memory complements the native memory of Claude Code and Codex,
which stays on your workstation and is never read or changed by the plugin.
Shared project facts go into the project memory; personal preferences stay in
the native memory. The plugin never commits or pushes.

### Resuming and next steps

- A new conversation resumes from the recorded step; pending questions are
  presented again exactly, without duplication. There is no reset command.
- A conversation change or a technical request is never treated as an answer
  or a deferral.
- At the end of framing, the plugin recommends the next useful action, usually
  `functional-design`, which is called directly: the guided workflow does not
  route it yet.

The step-by-step journey, questions, inputs, and outputs are described in the
[user guide](development/documentation/USER_GUIDE.md) (French).

### Verification commands

| Check | Command |
|---|---|
| Installed plugin | `claude plugin list` or `codex plugin list` |
| Current workflow step | `python3 plugins/project-design/skills/project-design/scripts/workflow.py status --project-root <project>` |
| Plugin tests | `python3 -m unittest discover -s development/tests/tools -q` |

### Repository structure

```text
.
├── .agents/plugins/marketplace.json     # Codex marketplace
├── .claude-plugin/marketplace.json      # Claude Code marketplace
├── plugins/
│   └── project-design/                  # Installable bundle
│       ├── .codex-plugin/plugin.json
│       ├── .claude-plugin/plugin.json
│       ├── README.md
│       ├── shared/                      # Models, terminology, quality rules
│       └── skills/
│           ├── project-design/          # SKILL.md, references/, scripts/
│           ├── project-framing/
│           ├── functional-design/
│           ├── document-project-canvas/
│           ├── chatbot/                 # Read-only project memory questions
│           ├── project-memory/          # Shared project memory, decisions, journal
│           ├── product-backlog/         # EPICs, user stories, estimation
│           ├── document-product-backlog/
│           ├── document-functional-design/
│           └── ...                      # Two placeholders
├── development/                         # Tests, fixtures, context, docs (not installed)
├── integrations/                        # Platform notes
├── AGENTS.md
├── CLAUDE.md
├── CHANGELOG.md
└── CONTRIBUTING.md
```

The `plugins/project-design/skills/` folder is the single source of the
skills. Both plugins and both marketplaces use it; `development/` is versioned
but never installed. The full architecture is described in the
[architecture overview](development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md).

### Maintainer validation

Before each release, run the tests, validate each modified skill, the Codex
plugin, and the Claude Code plugin and marketplace
(`claude plugin validate plugins/project-design`, `claude plugin validate .`),
follow the [test strategy](development/tests/TESTING.md), and update the
[CHANGELOG](CHANGELOG.md) and the user guide. Increment the version in
`plugins/project-design/.claude-plugin/plugin.json` for each release: Claude
Code does not detect an update when the version is unchanged. Then check a
real installation from the marketplace and test in a new conversation or
session. The full checklist is in [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Français

Marketplace Globalis fournissant le plugin `project-design` pour Codex et
Claude Code.

Le plugin structure la conception de projets applicatifs et logiciels :
cadrage et Project Canvas, conception fonctionnelle vivante, puis restitution
documentaire en Markdown, Microsoft Word ou Google Docs. Son skill `chatbot`
fait du dépôt la mémoire du projet : toute question reçoit une réponse
sourcée. Son skill `project-memory` tient une mémoire partagée par Git entre
chefs de projet (contexte, décisions, journal), à côté de la mémoire native de
Claude Code et de Codex. Il sépare la
connaissance projet de sa mise en forme, ne crée rien sans consentement
explicite et regroupe tous ses livrables sous `_project-design/` à la racine
du projet cible.

### Sommaire

- [Installation](#installation-1)
- [Mise à jour et désinstallation](#mise-à-jour-et-désinstallation)
- [Utilisation](#utilisation)
- [Skills disponibles](#skills-disponibles)
- [Ce que le plugin écrit dans un projet](#ce-que-le-plugin-écrit-dans-un-projet)
- [Reprise et suite](#reprise-et-suite)
- [Commandes de vérification](#commandes-de-vérification)
- [Structure du dépôt](#structure-du-dépôt)
- [Validation pour les mainteneurs](#validation-pour-les-mainteneurs)

### Installation

Le dépôt GitLab est privé : chaque installation directe depuis GitLab nécessite
un accès valide au groupe `globalis-ms` et une clé SSH enregistrée sur GitLab.

Pour des utilisateurs non techniques dans un workspace ChatGPT/Codex, un
administrateur peut installer ce plugin puis le publier dans le workspace en
sélectionnant les rôles autorisés. Les utilisateurs l'installent ensuite depuis
le répertoire graphique des plugins.

La marketplace et le plugin portent tous deux le nom `project-design` :
l'identifiant d'installation est donc `project-design@project-design`.

**Claude Code**

```bash
claude plugin marketplace add git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git
claude plugin install project-design@project-design
```

La même opération peut être réalisée depuis `/plugin` ou depuis le navigateur
de plugins de Claude Code Desktop. Redémarrer Claude Code avant la première
utilisation.

**Codex**

```bash
codex plugin marketplace add git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git
codex plugin add project-design@project-design
```

Le plugin peut aussi être installé depuis le répertoire des plugins de
l'application. Démarrer une nouvelle conversation avant la première
utilisation.

### Mise à jour et désinstallation

| Action | Claude Code | Codex |
|---|---|---|
| Mettre à jour | `claude plugin marketplace update project-design` puis `claude plugin update project-design@project-design` | `codex plugin marketplace upgrade project-design` puis `codex plugin add project-design@project-design` |
| Vérifier la version installée | `claude plugin list` | `codex plugin list` |
| Désinstaller | `claude plugin uninstall project-design@project-design` | `codex plugin remove project-design@project-design` |
| Retirer la marketplace | `claude plugin marketplace remove project-design` | `codex plugin marketplace remove project-design` |

Rafraîchir la marketplace avant la mise à jour du plugin, sinon l'ancienne
copie reste installée. Redémarrer Claude Code ou démarrer une nouvelle
conversation Codex après une mise à jour.

### Utilisation

#### Lancer un skill

| Assistant | Invocation |
|---|---|
| Claude Code | `/project-design:<skill>`, par exemple `/project-design:project-design` ou `/project-design:project-framing` |
| Codex | Nommer le skill dans la demande, par exemple `Utilise project-design pour /chemin/vers/mon-projet.` |

Les skills se déclenchent aussi sur une demande formulée naturellement, par
exemple « cadre mon projet ». Lancer l'assistant depuis la racine du projet
cible.

#### Parcours complet

Le parcours guidé se lance une seule fois avec `project-design` ; les étapes
suivantes sont de simples réponses dans la même conversation. Les commandes
sont données pour Claude Code ; dans Codex, nommer le skill dans la phrase
(`Utilise project-design pour …`).

**Étape 1 — Démarrage et accord**

- Commande : `/project-design:project-design`
- Exemple de prompt :

  ```text
  /project-design:project-design Guide la spécification de l'application
  située dans /chemin/vers/mon-projet.
  ```

- Le plugin présente les skills et les dossiers qu'il va créer, puis demande :
  « Acceptes-tu que j'utilise le plugin pour ce projet ? »
- Votre réponse : `Oui, j'accepte.` Un refus ne crée rien.
- Résultat : `_project-design/`, `_project-design/documents/` et un dossier
  `_sources/` vide (s'il manque) sont créés. `_sources/` vous appartient : le
  plugin le lit seulement et n'ajoute aucune règle `.gitignore`.

**Étape 2 — Étape à lancer**

- Question : « Quelle étape lancer ? » `project-framing` est proposé par
  défaut ; c'est la seule étape routée par le parcours guidé.
- Votre réponse : `Commence par le cadrage.`

**Étape 3 — Format de livraison**

- Le Canvas Markdown est toujours produit.
- Question : « Veux-tu aussi un document Word ou Google Docs ? » Si oui :
  « Quel modèle : un fichier local, un lien Drive ou la structure par
  défaut ? »
- Exemples de réponse : `Markdown seul.` ou
  `Aussi un document Word, avec la structure par défaut.`

**Étape 4 — Sources et socle technique**

- Le plugin vous invite à déposer ou copier vous-même vos documents où vous
  le souhaitez dans `_sources/`, y compris dans des sous-répertoires, à
  fournir des liens ou à décrire le projet dans la conversation. Il lance
  ensuite `sync-sources`, qui indexe les fichiers et en range des copies
  Markdown sous `_project-design/sources/`, et vous en donne le résumé.
- Question posée dans le même message : « Un socle technique est-il imposé ou
  déjà choisi ? Doit-il préparer des évolutions futures, par exemple d'autres
  canaux ou d'autres applications ? »
- Exemple de réponse :

  ```text
  J'ai déposé le brief et le manuel utilisateur de l'ancien outil dans
  _sources/. Le manuel définit le périmètre à reprendre. Aucun socle
  technique n'est imposé, mais l'outil devra s'ouvrir plus tard à une
  application mobile.
  ```

- Retrait optionnel : `Conserve mes sources à leur emplacement d'origine.`

**Étape 5 — Analyse et premier Canvas**

- Aucune saisie n'est nécessaire. Le plugin lit intégralement chaque source
  et rédige `_project-design/project-canvas.md` : en-tête (titre, sous-titre,
  version, documents de référence, versions successives), préambule, liste des
  parties, puis dix sections numérotées ; la liste des modules, le MVP et le
  Hors MVP (avec colonnes Profil, Source et Vérifié), les risques, les
  décisions et les questions sont en tableaux, et chaque élément cite sa
  source.
- Le message de livraison indique comment chaque source a été lue, signale
  toute source non lue et précise quelles solutions aux risques sont des
  propositions à valider.

**Étape 6 — Lots de questions**

- Le plugin présente toutes les questions de décision nécessaires,
  numérotées, avec options, conséquences et recommandation.
- Exemple de réponse :

  ```text
  1 : la réservation en ligne fait partie du MVP. 2 : un prêt dure 14 jours.
  Je reporte la question 5.
  ```

- Une question sans réponse affiche « À apporter » ; une question répondue
  garde son numéro et sa réponse. Les nouvelles questions apparues pendant un
  lot en attente sont proposées comme candidates pour le lot suivant. Les
  lots se succèdent jusqu'à ce que le Canvas soit prêt.

**Étape 7 — Validation du Canvas**

- Le plugin donne le lien du Canvas, résume les changements et les blocages
  restants, puis demande : « Approuves-tu le Canvas, ou veux-tu une nouvelle
  itération ? »
- Exemples de réponse : `J'approuve le Canvas.` ou
  `Nouvelle itération : précise le périmètre du module notifications.`

**Étape 8 — Document final (seulement si demandé à l'étape 3)**

- Aucune saisie n'est nécessaire : `document-project-canvas` est appelé
  automatiquement, produit `_project-design/documents/project-canvas.docx` ou
  un lien Google Docs natif, puis le vérifie.
- Pour produire ou refaire le document hors du parcours guidé :

  ```text
  /project-design:document-project-canvas Transforme le Canvas validé en
  document Word professionnel avec la structure par défaut.
  ```

**Étape 9 — Étape suivante : conception fonctionnelle**

- Le parcours guidé s'arrête après le cadrage et recommande la prochaine
  action. `functional-design` n'est pas routé par le parcours : l'appeler
  directement.

  ```text
  /project-design:functional-design Construis le Functional Design à partir du
  Canvas validé _project-design/project-canvas.md, sans architecture technique.
  ```

- Première question : « Souhaitez-vous figer le Canvas ? » (recommandé une fois
  le Canvas validé par le client). Un Canvas figé ne change plus sauf demande
  expresse. Puis les échelles du backlog : effort en jours idéaux ou en story
  points, valeur en MoSCoW ou en taille de T-shirt (XS à XL), priorité en entier
  (de 1 à 5 par défaut, ou jusqu'au nombre indiqué ; 1 est la plus haute) ou en taille de T-shirt,
  et le mode de rédaction : document complet, ou étape par étape (utilisateurs
  et droits, backlog et 2.1, processus, règles globales, spécifications
  détaillées), avec votre relecture et les remarques du skill à chaque étape.
- Extrants : `_project-design/functional-design.md`, dont la partie 2.1 liste
  chaque module avec toutes ses fonctionnalités, et
  `_project-design/product-backlog.md`, en deux parties MVP et Hors MVP créées
  à partir des lignes du Canvas, avec les colonnes Effort, Valeur et Priorité
  vides, intitulées selon vos échelles, que vous remplissez. Les deux fichiers
  restent synchronisés.
- Restitution : `/project-design:document-functional-design` produit les
  spécifications fonctionnelles en Markdown,
  `_project-design/documents/functional-design.md`, copie de tout l'artefact
  sous son cartouche.

**Étape 3 : structurer et estimer le backlog**

  ```text
  /project-design:product-backlog Reprends le backlog amorcé par
  functional-design et structure-le en EPIC et user stories.
  ```

- Premières questions, en un bloc, chacune avec une recommandation :
  orientation (une ligne par EPIC pour le chiffrage, ou une ligne par user
  story pour les sprints), colonnes, périmètre (MVP seul ou MVP et Hors MVP),
  vues de restitution, document du client qui exprime le besoin initial et
  marquage des écarts avec lui. Les échelles du fichier amorcé sont reprises.
- Extrant : `_project-design/product-backlog.md`, géré dès lors par
  `product-backlog` : user stories tracées vers leurs fonctionnalités et leurs
  sources, tableau « Estimation par EPIC » avec story points proposés, et vos
  valeurs Effort, Valeur et Priorité conservées. `functional-design` ne met
  plus à jour que son inventaire 2.1.
- Restitution : `/project-design:document-product-backlog` produit la vue
  détaillée, la vue par EPIC ou la version client en Markdown, Google Sheets,
  Excel, Word ou Google Docs.

**Reprendre dans une nouvelle conversation**

```text
/project-design:project-design Reprends le workflow dans /chemin/vers/mon-projet.
```

Le plugin lit l'étape enregistrée et reprend exactement là ; les questions en
attente sont reposées à l'identique, sans doublon.

#### Quelle commande pour quel besoin

| Besoin | Commande (Claude Code) |
|---|---|
| Démarrer ou reprendre le parcours guidé | `/project-design:project-design` |
| Cadrer directement un projet, hors parcours guidé | `/project-design:project-framing` |
| Créer ou faire évoluer la conception fonctionnelle | `/project-design:functional-design` |
| Produire le document du Canvas (Markdown, Word, Google Docs) | `/project-design:document-project-canvas` |
| Poser des questions sur le projet (réponses sourcées, lecture seule) | `/project-design:chatbot` |
| Initialiser, journaliser, consolider ou récupérer la mémoire de projet partagée ; prendre en main un projet | `/project-design:project-memory` |
| Structurer, estimer ou resynchroniser le backlog | `/project-design:product-backlog` |
| Produire les vues du backlog (Markdown, Google Sheets, Excel, Word, Google Docs) | `/project-design:document-product-backlog` |
| Produire les spécifications fonctionnelles (Markdown) | `/project-design:document-functional-design` |
| Vérifier un placeholder (`technical-design`, `document-technical-design`) | `/project-design:<skill>` — il décrit sa couverture prévue et ne crée rien |

#### Demandes types

Les commandes ci-dessous sont données pour Claude Code. Dans Codex, retirer le
préfixe `/project-design:<skill>` et nommer le skill dans la phrase.

| Objectif | Commande |
|---|---|
| Démarrer le parcours guidé | `/project-design:project-design Guide la spécification de l'application située dans /chemin/vers/mon-projet. Demande mon accord avant de créer _project-design/.` |
| Reprendre après un changement de conversation | `/project-design:project-design Reprends le workflow dans /chemin/vers/mon-projet à partir de la prochaine action enregistrée.` |
| Cadrer directement à partir de sources | `/project-design:project-framing Construis un Project Canvas en français à partir de docs/brief.md et docs/notes-atelier.md pour /chemin/vers/mon-projet.` |
| Créer la conception fonctionnelle | `/project-design:functional-design Construis le Functional Design à partir du Canvas validé _project-design/project-canvas.md, avec des identifiants stables et le Product Backlog synchronisé, sans architecture technique.` |
| Produire le document Word du Canvas | `/project-design:document-project-canvas Transforme le Canvas validé en document Word professionnel avec la structure par défaut et vérifie-le avant livraison.` |
| Reprendre le backlog | `/project-design:product-backlog Reprends _project-design/product-backlog.md, une ligne par user story, MVP et Hors MVP, et propose des story points par EPIC.` |
| Produire le backlog en Excel | `/project-design:document-product-backlog Produis la vue détaillée, la vue par EPIC et la version client en Excel et vérifie le fichier avant livraison.` |
| Interroger la mémoire du projet | `/project-design:chatbot` puis poser ses questions l'une après l'autre ; dire « terminé » pour sortir de la session |
| Initialiser la mémoire de projet | `/project-design:project-memory Initialise la mémoire de projet dans /chemin/vers/mon-projet et montre-moi les blocs de CLAUDE.md et AGENTS.md avant d'écrire.` |
| Clore la session | `/project-design:project-memory Clôture la session : propose les entrées de journal et les décisions, je les valide.` |
| Arriver sur un projet | `/project-design:project-memory Fais-moi la prise en main : état du projet, dernières décisions, derniers journaux, version du plugin et état Git.` |
| Vérifier un placeholder | `/project-design:technical-design Vérifie ce skill. S'il est encore un placeholder, présente sa couverture prévue et ne génère rien.` |

Plus la demande contient d'informations (sources, langue, format, décisions
déjà prises), moins le plugin pose de questions.

### Skills disponibles

| Skill | Statut | Rôle | Livrable |
|---|---|---|---|
| `project-design` | Implémenté | Entrée guidée : consentement, initialisation, choix d'étape, reprise entre conversations | `_project-design/project-design-state.json` (état de contrôle uniquement) |
| `project-framing` | Implémenté | Étape 1 : cadrage et Project Canvas en dix sections | `_project-design/project-canvas.md` |
| `functional-design` | Implémenté | Étape 2 : conception fonctionnelle vivante et Product Backlog synchronisé à partir d'un Canvas validé | `_project-design/functional-design.md`, `_project-design/product-backlog.md` |
| `document-project-canvas` | Implémenté | Restitution documentaire du Canvas validé | `_project-design/documents/`, `.docx` ou lien Google Docs |
| `chatbot` | Implémenté | Session de questions en lecture seule sur la mémoire du projet (`_sources/` et `_project-design/`) : réponse, sources, question complémentaire si besoin | Aucun (réponses dans la conversation) |
| `project-memory` | Implémenté | Mémoire de projet partagée, versionnée avec le projet, complémentaire de la mémoire native de Claude Code et Codex : contexte, registre des décisions, journal par auteur ; initialisation, clôture de session, consolidation, prise en main, récupération | `_project-design/memory/`, `_project-design/plugin.lock`, blocs délimités dans `CLAUDE.md` et `AGENTS.md` |
| `technical-design` | Placeholder | Conception technique future | Aucun |
| `product-backlog` | Implémenté | Étape 3 : reprise, EPIC, user stories et estimation proposée du backlog | `_project-design/product-backlog.md` |
| `document-functional-design` | Implémenté | Spécifications fonctionnelles en Markdown, toute la conception fonctionnelle sous son cartouche | `_project-design/documents/functional-design.md` |
| `document-technical-design` | Placeholder | Spécifications techniques futures | Aucun |
| `document-product-backlog` | Implémenté | Vues du backlog en Markdown, Google Sheets, Excel, Word ou Google Docs | `_project-design/documents/product-backlog.md`, `.xlsx`, `.docx` ou lien Google |

Un placeholder annonce son statut et ses entrées ou sorties prévues, mais ne
crée aucun fichier. Chaque skill spécialisé reste appelable directement.

### Ce que le plugin écrit dans un projet

Uniquement après consentement, et seulement ce qui a été demandé :

| Fichier | Rôle |
|---|---|
| `_project-design/project-design-state.json` | État de contrôle du parcours guidé : phase, choix, compteurs, historique ; jamais de contenu métier |
| `_project-design/project-canvas.md` | Project Canvas : position courante validée du projet |
| `_project-design/project-canvas-audit.md` | Audit de traçabilité, uniquement sur demande explicite |
| `_project-design/functional-design.md` | Conception fonctionnelle vivante, quand le skill est appelé |
| `_project-design/product-backlog.md` | Backlog amorcé à partir du Canvas par `functional-design`, puis géré par `product-backlog` (EPIC, user stories, estimation proposée) ; Effort, Valeur et Priorité remplis par l'utilisateur |
| `_project-design/documents/` | Documents finaux, par exemple `project-canvas.docx` |
| `_sources/` (organisation libre) | Vos documents sources ; le plugin les lit seulement ; les originaux font foi |
| `_project-design/sources/` (`index.json`, `index.md`, `md/`) | Index des sources et copies Markdown écrits par `sync-sources` ; lus en premier par les skills, jamais modifiés à la main ; la conversion des PDF requiert `pypdf` |
| `_project-design/memory/` (`memoire.md`, `decisions.md`, `journal/`) | Mémoire de projet partagée, écrite par `project-memory` seulement après votre validation ; un fichier de journal par jour et par auteur |
| `_project-design/plugin.lock` | Version minimale du plugin exigée par le projet ; un poste plus ancien reçoit une alerte |
| Bloc délimité dans `CLAUDE.md` et `AGENTS.md` | Charge la mémoire de projet au démarrage (import pour Claude Code, consigne de lecture pour Codex) ; le reste des fichiers n'est jamais réécrit |

La mémoire de projet s'ajoute à la mémoire native de Claude Code et de Codex,
qui reste sur votre poste et que le plugin ne lit ni ne modifie jamais. Les
faits partagés du projet vont dans la mémoire de projet ; les préférences
personnelles restent dans la mémoire native. Le plugin ne commite ni ne pousse
jamais.

### Reprise et suite

- Une nouvelle conversation reprend à l'étape enregistrée ; les questions en
  attente sont reposées à l'identique, sans doublon. Il n'existe pas de
  commande de réinitialisation.
- Un changement de conversation ou une demande technique n'est jamais
  considéré comme une réponse ou un report.
- À la fin du cadrage, le plugin recommande la prochaine action utile,
  généralement `functional-design`, qui s'appelle directement : le parcours
  guidé ne la route pas encore.

Le parcours pas à pas, les questions posées, les intrants et les extrants sont
décrits dans le [guide utilisateur](development/documentation/USER_GUIDE.md).

### Commandes de vérification

| Vérifier | Commande |
|---|---|
| Plugin installé | `claude plugin list` ou `codex plugin list` |
| Étape courante du parcours | `python3 plugins/project-design/skills/project-design/scripts/workflow.py status --project-root <projet>` |
| Tests du plugin | `python3 -m unittest discover -s development/tests/tools -q` |

### Structure du dépôt

L'arborescence est identique à celle de la [section anglaise](#repository-structure).
Le dossier `plugins/project-design/skills/` est l'unique source des skills.
Les deux plugins et les deux marketplaces utilisent cette même source ;
`development/` reste versionné mais n'est jamais installé. L'architecture
complète est décrite dans la
[vue d'ensemble de l'architecture](development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md).

### Validation pour les mainteneurs

Avant chaque publication, lancer les tests, valider chaque skill modifié, le
plugin Codex, puis le plugin et la marketplace Claude Code
(`claude plugin validate plugins/project-design`, `claude plugin validate .`),
suivre la [stratégie de test](development/tests/TESTING.md) et mettre à jour le
[CHANGELOG](CHANGELOG.md) et le guide utilisateur. Incrémenter la version de
`plugins/project-design/.claude-plugin/plugin.json` à chaque publication :
Claude Code ne détecte pas une mise à jour si la version reste identique.
Vérifier ensuite une installation réelle depuis la marketplace et tester dans
une nouvelle conversation ou session. La liste complète est dans
[CONTRIBUTING.md](CONTRIBUTING.md).

# Design — Arborescence `.project-design/`, `sources/`, `documents/` et skill `meeting`

Date : 2026-12-23 — statut : approuvé le 2026-12-23.

## Intention

Simplifier l'usage du plugin : à la racine du projet, l'utilisateur ne voit
que deux dossiers utiles, `sources/` (ses documents d'entrée) et
`documents/` (les documents produits, toujours à jour en Markdown). Toute la
mécanique du plugin (fichiers de travail, état, mémoire, index et copies
Markdown des sources) passe dans un dossier caché `.project-design/`, que
l'utilisateur n'a pas besoin d'ouvrir.

Ranger les sources par nature (`init`, `meeting`, `other`), faciliter leur
dépôt depuis l'interface de Claude ou de Codex, ajouter un skill `meeting`
qui range les documents d'une réunion, et vérifier à chaque message que
`sources/` et `documents/` restent en ordre.

## Objectifs, non-objectifs, anti-objectifs

Objectifs :

- nouvelle arborescence `.project-design/`, `sources/`, `documents/`, et
  migration proposée aux projets existants ;
- après chaque étape validée, le document Markdown du livrable est mis à
  jour dans `documents/<livrable>/` ; l'utilisateur y lit les livrables et y
  saisit ses valeurs du backlog ;
- `sources/` propose `init` (documentation initiale), `meeting` (comptes
  rendus, restitutions, transcriptions) et `other` (autres documents, par
  exemple les retours du client) ;
- au démarrage, le plugin demande les documents initiaux et les range dans
  `sources/init` ;
- le skill `meeting` range les documents d'une réunion dans
  `sources/meeting/aaaammjj_workshop` ou `aaaammjj_committee` et propose
  leur indexation ;
- à chaque message, un écart dans `sources/` ou `documents/` est expliqué
  et une remise en ordre proposée.

Non-objectifs (cette version) :

- `meeting` n'analyse pas la réunion (ni décision, ni réponse aux questions,
  ni changement de la conception fonctionnelle ou du backlog) ;
- aucun changement de la conversion des sources ni du contenu des
  livrables ;
- pas de choix de modèle documentaire (toujours différé).

Anti-objectifs :

- modifier, écraser ou supprimer un document source ;
- déplacer ou renommer quoi que ce soit sans l'accord de l'utilisateur, en
  dehors de la création de dossiers vides ;
- perdre une valeur ou une modification saisie par l'utilisateur ;
- répéter dans une conversation une proposition que l'utilisateur a
  refusée ;
- chercher des fichiers hors du dossier du projet ou lire la mémoire native
  de Claude ou de Codex.

## Arborescence cible

```text
<projet>/
├── sources/                      # documents d'entrée, à l'utilisateur
│   ├── init/                     # documentation initiale
│   ├── meeting/
│   │   └── aaaammjj_workshop/    # ou aaaammjj_committee, suffixe _2, _3…
│   └── other/                    # autres documents
├── documents/                    # documents produits, un dossier par livrable
│   ├── project-canvas/           # project-canvas.md (+ .docx, lien Google)
│   ├── functional-design/
│   └── product-backlog/          # product-backlog.md (+ tableurs, Word…)
└── .project-design/              # mécanique du plugin, versionnée
    ├── project-canvas.md         # fichiers de travail des skills métier
    ├── functional-design.md
    ├── product-backlog.md
    ├── project-design-state.json
    ├── plugin.lock
    ├── memory/
    └── sources/                  # index.json, index.md, md/
```

Les noms de dossiers sont en anglais quelle que soit la langue du projet.
`.project-design/`, `sources/` et `documents/` sont versionnés par Git ;
le plugin ne commite jamais. L'import de `CLAUDE.md` devient
`@.project-design/memory/memoire.md`.

Quand `sources/` ou `documents/` existe déjà sans avoir été créé par le
plugin (dépôt de code, par exemple), le plugin demande avant de l'utiliser ;
sur refus, il s'arrête et l'explique.

## Approches retenues

- Opérations sur les fichiers : un script commun `source_intake.py`,
  partagé par le démarrage, les skills et `meeting`, plutôt que des
  consignes seules — un seul garde-fou garantit « jamais écraser ni
  supprimer », de la même façon dans Claude et Codex, et il est testable.
- Lecture et saisie : documents Markdown mis à jour automatiquement dans
  `documents/` (option a) plutôt que la lecture des fichiers de travail
  cachés.
- Vérification à chaque message : un hook `UserPromptSubmit` livré avec le
  plugin (Claude Code et Codex), plutôt qu'une consigne dans `CLAUDE.md` et
  `AGENTS.md` (peut être oubliée) ou une vérification limitée aux appels de
  skills (pas « à chaque message »).

## Conception

### 1. Chemins et règles d'écriture

Un module unique de chemins (par exemple dans `init_workspace.py`) définit
`.project-design/`, `sources/` et `documents/`, et les anciens noms pour la
migration. Tous les scripts et toutes les références passent par lui.
`find_project_root` reconnaît `.project-design/`, puis l'ancien
`_project-design/`, puis la racine Git.

Le plugin lit `sources/` et n'y fait que :

1. créer `init`, `meeting`, `other` et un dossier de réunion ;
2. copier un fichier dont l'utilisateur donne le chemin, l'original restant
   en place ;
3. déplacer, avec accord, un fichier ou un sous-dossier à l'intérieur de
   `sources/`, ou depuis le dossier du projet vers `sources/` ;
4. rien d'autre : jamais de modification de contenu, d'écrasement, de
   suppression ni de sortie de `sources/`.

`ManagedWriter` (`source_sync.py`) continue d'interdire toute écriture dans
`sources/`. `IntakeWriter` (`source_intake.py`) n'autorise que les
opérations 1 à 3 : cible hors de `sources/`, lien symbolique, cible
existante ou absence de `--confirmed` (sauf création de dossier) sont
refusés ; une copie est vérifiée par SHA-256.

Dans `documents/`, seuls les skills `document-*` écrivent, chacun dans le
sous-dossier de son livrable.

### 2. Documents Markdown à jour dans `documents/`

À la fin de chaque livraison validée d'un skill métier (Canvas approuvé ou
mis à jour, conception fonctionnelle livrée, backlog livré), le skill métier
lance le skill documentaire correspondant en Markdown, sans question :
`document-project-canvas`, `document-functional-design`,
`document-product-backlog` (vue détaillée). Les skills métier ne
connaissent toujours aucun format : ils ne font que passer la main. Word,
Excel, Google Docs ou Sheets restent sur demande, dans le même sous-dossier.

L'utilisateur saisit Effort, Valeur et Priorité dans
`documents/product-backlog/product-backlog.md`. `product-backlog` reprend
ces valeurs sur demande, comme pour un tableur : il liste les écarts avec
le fichier de travail, identifiant par identifiant, et n'écrit que ce que
l'utilisateur accepte. Avant de régénérer ce document, `document-product-
backlog` vérifie qu'aucune valeur saisie n'est en attente ; sinon il passe
la main à `product-backlog`, sans rien écraser.

Une modification faite à la main dans un document de `documents/` (Canvas,
conception fonctionnelle ou autre cellule du backlog) est repérée avant
toute régénération, grâce à l'empreinte notée à la génération précédente.
Le skill documentaire s'arrête, montre la modification à l'utilisateur et
propose de la reporter dans le fichier de travail par le skill métier
concerné, avec une trace dans l'historique. Sans accord, rien n'est écrasé.
Décision de l'utilisateur du 2026-12-23 (option a).

### 3. Script `source_intake.py`

Dans `plugins/project-design/skills/project-design/scripts/`, mode isolé,
sortie JSON.

| Commande | Rôle |
| --- | --- |
| `ensure-layout` | crée `sources/`, `init`, `meeting`, `other` qui manquent (idempotent) |
| `status` | sans écriture : `layout` (`ok`, `missing`, `legacy`), fichiers non indexés, fichiers hors des trois dossiers, dossiers de réunion mal nommés |
| `copy-in --to <dossier> --file <chemin>… --confirmed` | copie des fichiers donnés par l'utilisateur |
| `move --path <chemin> --to <dossier>[/<sous-chemin>] --confirmed` | déplace un fichier ou un sous-dossier |
| `meeting-folder --type workshop\|committee --date AAAA-MM-JJ [--another] [--confirmed]` | renvoie et crée `meeting/aaaammjj_<type>` ; `--another` donne `_2`, `_3` |
| `find-candidates` | fichiers non indexés du dossier du projet, du plus récent au plus ancien, hors `.git`, `.project-design`, `documents`, dossiers cachés et de dépendances |

Copie : un fichier de même SHA-256 déjà présent est ignoré (« déjà
présent ») ; un nom pris par un autre contenu reçoit ` (2)`, ` (3)`… avant
l'extension. Un chemin situé dans les dossiers internes de Claude ou de
Codex est refusé (garde-fou de la mémoire native) : l'utilisateur dépose le
fichier lui-même. Un fichier suivi par Git peut être déplacé, avec un
avertissement.

`layout` : `ok` quand les trois dossiers existent (un dossier dont le nom ne
diffère que par la casse compte et est réutilisé tel quel ; un ou deux
dossiers manquants sont créés sans question) ; `legacy` quand `sources/`
contient au moins un fichier et aucun des trois dossiers ; `missing` sinon.

L'indexation reste faite par `source_workspace.py sync-sources`, qui
reconnaît un fichier déplacé par son SHA-256 et garde son historique et sa
copie Markdown.

### 4. Démarrage (`project-design`)

- Le démarrage consenti crée `.project-design/`, `sources/` avec ses trois
  dossiers, et `documents/`.
- Phase `awaiting_sources` : le plugin demande les documents initiaux ; un
  fichier joint dont le chemin est connu est copié dans `sources/init` ;
  sinon il invite l'utilisateur à les y déposer. Il propose ensuite
  `sync-sources`. Un fichier qui n'existe que dans la conversation n'est
  jamais recréé : l'utilisateur le dépose lui-même.
- En mode « sources à leur emplacement d'origine », ni question de
  réorganisation ni repérage ; `meeting` range quand même dans
  `sources/meeting/`.

### 5. Migration des projets existants

Quand un projet contient `_project-design/` sans `.project-design/`, le
hook et chaque skill proposent la migration, une fois par conversation
tant qu'elle n'est pas faite, en expliquant ce qui va changer. Sur accord,
une commande `migrate-layout --confirmed` (dans `init_workspace.py` ou un
script dédié) :

- renomme `_project-design/` en `.project-design/` et `_sources/` en
  `sources/` ;
- déplace `_project-design/documents/*` dans `documents/<livrable>/` selon
  le nom du fichier (`project-canvas*`, `functional-design*`,
  `product-backlog*`), les autres dans `documents/` avec un signalement ;
- met à jour les chemins de `.project-design/sources/index.json`, des
  copies Markdown, de l'état du parcours (document Word, modèle local) et
  le bloc géré de `CLAUDE.md` et `AGENTS.md` (un bloc modifié à la main est
  signalé, jamais écrasé) ;
- s'arrête sans rien changer si une cible existe déjà (voir l'arborescence
  cible) ;
- produit les documents Markdown manquants dans `documents/`.

Puis elle pose la question de réorganisation de `sources/` (section 6).
Tant que la migration est refusée, le plugin fonctionne avec les anciens
noms.

### 6. Réorganisation de `sources/` (ancienne version)

Quand `status` renvoie `layout: legacy` : « Souhaitez-vous revoir
l'organisation de vos documents dans `sources/` ? »

- oui : tableau élément → dossier (`init`, `meeting/aaaammjj_<type>`,
  `other`, ou « laisser en place »), avec la raison ; un sous-dossier est
  déplacé entier en gardant son organisation (`CCTP/` devient
  `init/CCTP/`) ; pour un document de réunion, type et date sont déduits du
  nom ou du contenu et présentés comme proposition, sinon demandés ; les
  déplacements acceptés sont appliqués, les trois dossiers créés, puis
  l'indexation proposée ;
- non : les trois dossiers sont créés vides, rien n'est déplacé.

La présence des trois dossiers marque la question comme posée.

### 7. Vérification à chaque message (hook)

Hook `UserPromptSubmit` déclaré dans le plugin (`hooks/hooks.json`, référencé
par les manifestes Claude et Codex), qui lance en mode isolé un script en
lecture seule, par exemple `layout_check.py` :

- sans `.project-design/` ni `_project-design/` au-dessus du dossier
  courant : aucune sortie ;
- rapide (objectif : moins d'une seconde) : liste les dossiers et compare
  les chemins à l'index, sans calcul d'empreinte ni lecture de contenu,
  sauf le tableau du backlog de `documents/` ;
- n'écrit rien et n'ajoute une note de contexte que s'il y a un écart :
  migration à faire, réorganisation de `sources/` (`legacy`), fichiers hors
  des trois dossiers, documents non indexés, dossier de réunion mal nommé,
  fichier de `documents/` hors du sous-dossier de son livrable, document
  plus ancien que son fichier de travail, valeurs du backlog saisies dans
  `documents/` et pas encore reprises ;
- la note demande à l'assistant d'expliquer l'écart en une ou deux phrases,
  de proposer la remise en ordre, de n'agir qu'avec accord, et de ne pas
  répéter une proposition refusée plus tôt dans la conversation.

Dans Codex, les hooks d'un plugin ne s'activent qu'après validation par
l'utilisateur (`/hooks`) : le guide l'indique, et les skills font la même
vérification (`source_intake.py status`, `layout_check.py`) à leur
démarrage, pour le cas où le hook n'est pas actif. `chatbot`, en lecture
seule, signale seulement et nomme le skill qui peut agir.

### 8. Skill `meeting` (méthodologie 0.1)

Rôle : secrétaire de réunion. Skill de support, comme `chatbot` et
`project-memory`. Déroulé :

1. présentation brève (règle commune des skills) ;
2. type : Atelier (`workshop`) ou Comité projet (`committee`) ;
3. date (JJ/MM/AAAA) ;
4. si `meeting/aaaammjj_<type>` existe, même réunion (ajout de documents) ou
   autre (`_2`) ;
5. création du dossier ;
6. fichiers joints copiés ; sans fichier joint, le skill donne le chemin du
   dossier et attend « c'est bon » ;
7. dossier vide après « c'est bon » : `find-candidates`, proposition de
   déplacement (tableau, accord en un bloc) ; rien trouvé : il le dit et
   redonne le chemin ;
8. proposition d'indexation ; message de livraison : dossier, fichiers
   rangés, copies Markdown produites ou en échec.

Si `.project-design/` manque, le skill s'arrête et propose `project-design`.
Si un ou plusieurs des trois dossiers manquent, il les crée.

### 9. Lecture d'un dossier caché

Certains outils de recherche ignorent les dossiers cachés. Les skills lisent
`.project-design/` par chemin explicite ; une recherche dans les copies
Markdown des sources (`chatbot` surtout) inclut les dossiers cachés.

### 10. Versions et documentation

- Plugin `2.0.0` (changement d'arborescence, migration) ; `project-design`
  0.10, `meeting` 0.1 ; méthodologies des skills qui lisent les sources, des
  skills métier (passage de main au skill documentaire) et des skills
  documentaires (sous-dossiers de `documents/`) incrémentées.
- Dixième skill : inventaire, README (EN/FR), guide utilisateur (dont la
  validation `/hooks` dans Codex), vue d'architecture, manifestes, CHANGELOG,
  `PROJECT_CONTEXT.md`, recette manuelle `meeting.md` et recettes existantes.
- Tests : chemins et migration, `source_intake.py`, `layout_check.py`
  (silence sans écart, chaque écart, durée), contrat `meeting`, passage de
  main documentaire, import des valeurs saisies dans `documents/`.

## Décisions validées

- Repérage des nouveaux documents limité à `sources/` ; seul `meeting`,
  après « c'est bon » sans fichier trouvé, cherche dans le dossier du projet.
- `find-candidates` ne filtre pas par date.
- Un document indexé n'est plus proposé ; un refus d'indexation est
  reproposé en une ligne à la session suivante.

## Choix du concepteur (seconde relecture du 2026-12-23)

- **Migration refusée :** le projet garde le comportement 1.0.0 (anciens
  noms, pas de dossiers `init`/`meeting`/`other`, pas de `meeting`, pas de
  documents automatiques) ; seule la proposition de migration revient, une
  fois par conversation. Les nouveautés exigent la migration : aucun script
  ne gère deux arborescences, sauf pour détecter l'ancienne.
- **Plusieurs chefs de projet :** la migration relève
  `minimum_plugin_version` à `2.0.0` dans `.project-design/plugin.lock`, et
  son message demande de faire mettre à jour le plugin par les collègues
  avant qu'ils récupèrent le commit. Un projet qui contient à la fois
  `.project-design/` et un ancien `_project-design/` ou `_sources/` est
  signalé ; le plugin propose de rapatrier ce qui manque, avec accord, sans
  rien supprimer.
- **Règle `/_sources/` du `.gitignore` :** la migration la remplace par
  `/sources/` et le dit, pour garder le choix de confidentialité de
  l'utilisateur.
- **Propriété de `sources/` et `documents/` :** un dossier déjà présent et
  non vide est utilisé seulement après accord ; refus : arrêt expliqué. Pas
  de nom configurable. Une fois `.project-design/` créé, la question ne
  revient plus.
- **Moment de régénération :** après chaque étape validée, y compris en
  rédaction étape par étape de la conception fonctionnelle (le document
  montre alors les parties « À rédiger », comme le fichier de travail).
- **Empreintes des documents produits :** à chaque génération, le skill
  documentaire note dans `.project-design/documents.json` l'empreinte
  SHA-256 du fichier de travail et celle du document produit. Le hook
  calcule l'empreinte des seuls fichiers de travail et documents produits
  (petits), jamais des sources ; un document est en retard quand
  l'empreinte du fichier de travail a changé, et modifié à la main quand la
  sienne a changé. La date de modification n'est jamais utilisée (un
  `git pull` la change).
- **Chemins réécrits par la migration :** fichiers de travail et
  `memory/memoire.md` ; jamais le registre des décisions ni le journal
  (ajout seulement) ni la partie de `CLAUDE.md`/`AGENTS.md` hors du bloc
  géré : les mentions de l'ancien chemin y sont listées à l'utilisateur.

## Laissé au constructeur

- découpage interne des scripts et partage de code ;
- liste des dossiers de dépendances ignorés ;
- format exact de la sortie du hook pour Claude Code et Codex (à vérifier
  sur les deux) ;
- texte des messages, dans la langue de l'utilisateur.

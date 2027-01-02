# Guide utilisateur de `project-design`

Ce guide résume les actions prises en charge par le plugin, les questions qu'il
pose, les informations à lui fournir et les livrables obtenus.

Dernière vérification : 2 janvier 2027 (version 2.2.2).

## Capacités disponibles

| Skill | Statut | Action | Extrant |
| --- | --- | --- | --- |
| `project-design` | Disponible | Guide le parcours, mémorise son avancement, range les documents initiaux dans `sources/init`, migre un projet 1.0.0 et propose de réorganiser `sources/` | État du parcours et livrables des skills appelés |
| `project-framing` | Disponible | Clarifie le besoin et construit le Project Canvas | `.project-design/project-canvas.md` |
| `functional-design` | Disponible directement | Crée, vérifie ou fait évoluer la conception fonctionnelle | `.project-design/functional-design.md`, `.project-design/product-backlog.md` |
| `meeting` | Disponible directement | Secrétaire de réunion : range les documents d'un atelier ou d'un comité projet dans `sources/meeting/` et propose leur indexation, puis la mise à jour de la mémoire du projet tirée des documents classés, écrite seulement après votre validation ; ne résume jamais la réunion | `sources/meeting/aaaammjj_workshop` ou `aaaammjj_committee` |
| `document-project-canvas` | Disponible | Met en forme un Canvas validé sans changer son contenu et tient à jour tous ses documents | `documents/project-canvas/` : Markdown, Word ou Google Docs |
| `chatbot` | Disponible directement | Répond à vos questions sur le projet à partir de ses sources, de ses livrables et de sa mémoire partagée | Aucun fichier : réponses dans la conversation |
| `project-memory` | Disponible directement | Tient la mémoire de projet partagée par Git : contexte, décisions, journal ; prise en main d'un projet | `.project-design/memory/`, `.project-design/plugin.lock` |
| `product-backlog` | Disponible directement | Reprend le backlog amorcé, le structure en EPIC et user stories et propose une estimation | `.project-design/product-backlog.md` |
| `document-functional-design` | Disponible directement | Produit les spécifications fonctionnelles : copie de toute la conception fonctionnelle sous son cartouche | `documents/functional-design/` : Markdown, Word ou Google Docs |
| `document-product-backlog` | Disponible directement | Produit les vues du backlog (détaillée, par EPIC, version client) | `documents/product-backlog/` : Markdown, Excel ou Google Sheets (Word ou Google Docs sur demande) |

La conception technique reste hors du plugin : le Canvas en cadre seulement
les contraintes dans sa section 6 (stack cible, contraintes techniques,
infrastructure cible, reprise de données). Le rejeu correctif ciblé des dernières adaptations de
`project-framing` et `document-project-canvas`, ainsi que le rejeu des fixtures
et le test manuel de `functional-design`, restent à réaliser.

## Accueil, mémoire automatique et étape suivante

### L'accueil sur un projet vierge

Quand le dossier ne contient pas encore `.project-design/`, le premier skill
appelé (`project-design`, `project-framing`, `functional-design`,
`product-backlog` ou `meeting`) commence par le même accueil. Il dit en peu de
mots ce que fait le plugin (cadrer et spécifier un projet applicatif : Project
Canvas, conception fonctionnelle, backlog, jusqu'aux documents à transmettre),
ce qu'un « Oui » crée :

- `sources/` avec `init/`, `meeting/` et `other/` : vos documents d'entrée ;
- `documents/` : les livrables ;
- `.project-design/` (dossier caché) : la mémoire du projet, les copies
  Markdown des sources, les fichiers de travail, les décisions et le journal ;
- un bloc délimité dans `CLAUDE.md` et `AGENTS.md` qui charge cette mémoire (les
  fichiers sont créés s'ils manquent, leur contenu existant est conservé) ;

puis la garantie « Rien n'est jamais supprimé ni écrasé sans ton accord », et
enfin la question « Initier le projet ? » avec deux choix, Oui et Non (un
composant de choix quand la plateforme en propose un, du texte sinon).

- Un « Oui » explicite est exigé : le silence ou une réponse ambiguë ne vaut pas
  accord.
- « Non » ne crée rien ; le plugin dit comment revenir plus tard.
- Un seul « Oui » crée l'arborescence, la mémoire et les blocs, sans seconde
  question. Si `sources/` ou `documents/` existe déjà et n'est pas vide, la
  question dédiée (« utiliser ce dossier tel quel ? ») est posée juste après le
  « Oui » et avant toute création ; un refus ne crée rien.
- Le plugin refuse un dossier qui n'est pas une cible valable (dossier
  personnel, racine du système, dossiers de la mémoire native) et ne crée rien.
- L'accueil nomme le dossier cible (son nom et son chemin). Si vous ouvrez la
  session dans un sous-dossier d'un projet existant (par exemple `sources/init`),
  le plugin reprend ce projet, le dit en une ligne et ne crée rien dans le
  sous-dossier.

Après l'initialisation, le plugin présente les skills dans cet ordre :
`project-framing`, `functional-design`, `product-backlog` ; à côté, `meeting`,
`chatbot` et `project-memory`. Les skills `document-*` ne sont pas présentés :
le plugin les lance lui-même. Un skill appelé directement sur un projet vierge
montre cet accueil, puis présente brièvement son rôle et continue son travail.

Tous les messages du plugin sont dans votre langue, déduite de vos messages ;
en anglais quand elle ne peut pas être déduite. En français, le plugin vous
tutoie. Les noms de dossiers restent en anglais. La mémoire est créée en
français si vous écrivez en français, en anglais sinon (l'accueil le dit pour
une autre langue).

### La mémoire se tient toute seule aux étapes validées

À chaque étape validée (clôture d'un lot de questions, approbation du Canvas,
accord sur une étape ou sur la rédaction complète de la conception fonctionnelle,
livraison de la conception fonctionnelle ou du backlog, réunion rangée), le
skill écrit **une** entrée de journal, sans vous poser de question : elle est
écrite en même temps que l'étape.

Les décisions et les faits à retenir passent par l'accord de l'étape :

- le message qui demande votre accord liste, sous « À noter », les décisions
  (avec qui décide et la source) et les faits à garder dans `memoire.md` ;
- votre « oui » valide ces éléments tels que vous les avez corrigés ; il n'y a
  pas de question supplémentaire ;
- une décision que vous n'avez pas vue sous « À noter » n'est pas écrite : seule
  l'entrée de journal l'est, et la décision attend la prochaine étape ;
- le skill dit ensuite : « Noté dans le journal », avec les `DEC-nnn` créés.

`chatbot` et les skills `document-*` n'écrivent jamais dans la mémoire.
`project-memory` garde ses modes manuels : clôture de session pour ce qui s'est
passé hors d'une étape validée, consolidation, prise en main d'un nouveau
membre, récupération.

Sur un projet déjà commencé sans mémoire, ou dont le bloc de `CLAUDE.md` ou
`AGENTS.md` vient d'une version précédente du plugin, le plugin fait au plus une
proposition par conversation (création de la mémoire, mise à jour du bloc) et
n'écrit rien dans `CLAUDE.md` ou `AGENTS.md` sans votre accord. Un bloc modifié
à la main est signalé et jamais écrasé.

La mémoire native de Claude Code ou de Codex continue de fonctionner comme
d'habitude, y compris pendant un skill : les scripts du plugin ne la lisent, ne
l'écrivent ni ne la déplacent jamais.

### Prochaine étape conseillée et « où en est-on ? »

À la fin d'une étape validée ou d'une livraison (jamais à chaque message), le
skill termine par une ligne « Prochaine étape conseillée » : le skill à lancer,
le fait qui le justifie et la phrase à taper, avec au plus deux « Autres
options ». Exemple : « Prochaine étape conseillée : `functional-design`, parce
que le Canvas de Démo est approuvé. À taper : « Lance functional-design sur
Démo. » »

Vous pouvez aussi demander « où en est-on ? » à tout moment pour obtenir l'état
du projet et la même recommandation. Les deux viennent du script en lecture
seule `project_status.py`, qui lit le projet et n'écrit jamais rien.

## Démarrer le parcours guidé

Prompt conseillé :

```text
Utilise project-design pour cadrer mon projet situé dans
/chemin/vers/mon-projet. Guide-moi étape par étape et demande mon accord avant
de créer ou réutiliser le dossier .project-design/.
```

## Étapes du parcours

| Étape | Ce que le plugin demande | Ce que vous fournissez | Résultat |
| --- | --- | --- | --- |
| 1. Autorisation | Accord pour utiliser le plugin et créer l'arborescence (`.project-design/`, `sources/`, `documents/`) ; puis les documents initiaux | Confirmation explicite ; chemins ou pièces jointes des documents initiaux | Arborescence, fichier d'état, documents initiaux copiés dans `sources/init` |
| 2. Étape | Quelle étape lancer ; `project-framing` est proposé par défaut | Choix de `project-framing` | Étape enregistrée |
| 3. Livrables | Formats du Canvas en plus du Markdown : aucun, Word, Google Docs ou les deux ; pas de question de modèle | Format | Choix enregistré dans `.project-design/documents.json` |
| 4. Projet | Description, documents déposés dans `sources/` ou liens, et socle technique imposé ou choisi | Brief, notes, règles, décisions, manuels ou liens utiles | Sources indexées et converties en Markdown, intrants prêts pour l'analyse |
| 5. Cadrage | Questions de décision réellement nécessaires | Réponses complètes, partielles ou reports explicites | Canvas progressivement complété |
| 6. Validation | Approbation du Canvas ou demande d'une nouvelle itération, puis « Faut-il créer une nouvelle version ? » | Accord ou corrections ; décision de version | Canvas validé, version éventuelle inscrite dans son en-tête |
| 7. Document | Rien de plus : les formats sont déjà enregistrés | Rien | Tous les documents du Canvas à jour et vérifiés |

Les choix explicites déjà fournis sont réutilisés sans vous les redemander.
Si vous n'avez pas encore choisi, le plugin recommande un démarrage par le
cadrage et un Canvas Markdown seul, puis vous invite à déposer vos sources dans
`sources/`. Il
enregistre les transitions dans l'ordre et attend les accords nécessaires.

### Un appui pour décider

À chaque point important, le plugin indique le livrable en cours, ce qui bloque
et la prochaine action recommandée. Pour une décision, il explique les options
et leurs conséquences, puis recommande une option lorsque les sources le
permettent. Sinon, il précise l'information manquante pour se prononcer.
Vous pouvez choisir une autre réponse ou reporter explicitement la décision.
Une recommandation ne devient jamais automatiquement une décision du projet.

### Faits, interprétations et propositions

Tous les skills suivent une même règle, qui prime sur toutes les autres :
chaque fait sur le projet est donné avec sa preuve (document, section, page,
minute ou ligne), rien n'est inventé, et une information absente des sources
est signalée comme telle, avec ce qui permettrait de l'obtenir (question au
client, document manquant). Deux sources qui se contredisent sont montrées
toutes les deux ; une information datée garde sa date.

Le plugin reste force de proposition. Toute proposition qui ne vient pas de vos
sources commence par « Proposition (sans source projet) : », indique sur quoi
elle s'appuie (bonne pratique nommée, recherche avec sa référence, retour
d'expérience documenté ou raisonnement à partir des faits du projet), son
niveau de confiance et ce qui permettrait de la confirmer. Elle reste une
proposition tant que vous ou le client ne l'avez pas validée. Une recherche sur
le web ne contient jamais le nom du client ni celui du projet.

Les choix peuvent être présentés dans une interface interactive lorsque
l'environnement le permet, ou directement dans la conversation.

### Questions posées pendant le cadrage

Le plugin pose uniquement les questions dont la réponse conditionne le projet,
par exemple :

- quel périmètre doit être retenu ;
- quelle décision bloque la conception fonctionnelle ;
- quelle contrainte technique (stack, infrastructure, reprise) doit être connue ;
- quelle information manque avant de préparer un backlog fiable.

Il n'applique aucune limite arbitraire au nombre de questions. Vous pouvez
répondre à tout le lot, répondre partiellement ou reporter explicitement une
question. Les questions figurent dans un tableau `N° | Question | Réponse` à
numérotation stable : une question sans réponse affiche « À apporter », une
question répondue garde sa ligne avec la réponse retenue. Les questions sans
réponse sont reprises à l'identique dans une conversation suivante. Une
question nouvelle découverte pendant un lot en attente n'est pas ajoutée au
Canvas : elle est proposée sous « Questions candidates pour le prochain lot »
et ouverte à l'itération suivante.

Le lot est ordonné selon les blocages et les dépendances : le plugin indique
par où commencer, sans masquer les autres questions nécessaires. Un lot
nombreux (plus d'une dizaine de questions) est présenté par thème, avec un
ordre de réponse suggéré : vous pouvez répondre groupe par groupe. Après une
réponse, il résume le changement et les décisions encore attendues. Les
questions explicitement reportées restent distinctes des questions actives et
ne sont pas automatiquement reposées à la reprise. Un report ne supprime pas
son éventuel effet bloquant.

Exemple de réponse :

```text
Le périmètre validé couvre uniquement la France. L'authentification utilisera
le SSO existant. Je reporte la décision sur la durée d'archivage.
```

## Arborescence du projet

Depuis la version 2.0.0, un projet comporte trois emplacements. Leurs noms
restent en anglais quelle que soit la langue du projet.

```text
mon-projet/
├── sources/              # vos documents d'entrée
│   ├── init/             # documentation initiale
│   ├── meeting/          # un dossier par réunion : aaaammjj_workshop, aaaammjj_committee
│   └── other/            # autres documents, par exemple retours du client
├── documents/            # documents générés, un dossier par livrable
│   ├── project-canvas/
│   ├── functional-design/
│   └── product-backlog/
└── .project-design/      # caché : fichiers de travail, état, index des sources, mémoire
```

Au démarrage, après votre accord, le plugin vous demande les documents
initiaux et les copie dans `sources/init` (vos originaux restent où ils sont),
puis crée les trois dossiers. Un `sources/` ou un `documents/` déjà présent et
non vide n'est utilisé qu'après votre accord.

Si `sources/` contenait déjà des documents avant le démarrage, le plugin vous
pose une seule fois la question : « Souhaitez-vous revoir l'organisation de vos
documents dans `sources/` ? ». Si vous acceptez, il propose, dans un tableau,
de ranger chaque document dans `init/`, `meeting/` ou `other/` ; rien n'est
déplacé sans votre accord.

Quand un document nouveau apparaît ailleurs dans `sources/`, le plugin
propose de le ranger dans le bon dossier et de l'indexer. Si vous refusez
l'indexation, elle vous est reproposée, en une ligne, à la conversation
suivante.

### Les réunions

Lancez `meeting` (`/project-design:meeting` dans Claude Code, ou nommez le
skill dans Codex) pour ranger les documents d'un atelier ou d'un comité projet.
Il demande le type de réunion (« Atelier » ou « Comité projet ») et sa date
(`JJ/MM/AAAA`), crée `sources/meeting/aaaammjj_workshop` ou
`aaaammjj_committee` (puis `_2`, `_3` pour une autre réunion du même jour),
copie les fichiers joints ou attend que vous les y déposiez et que vous disiez
« c'est bon ». Si le dossier reste vide, il cherche les fichiers dans le
projet et vous propose de les déplacer. Il propose ensuite leur indexation.

Si vous acceptez l'indexation, il propose de lire les documents qu'il vient de
ranger (eux seulement) pour mettre à jour la mémoire du projet :

- les décisions que le document présente explicitement comme décidées, chacune
  avec son décideur et sa source (dossier, fichier, section ou référence comme
  « D03 ») ; jamais une proposition, une piste, une hypothèse ou une question
  ouverte ; en cas de doute, il vous pose la question ;
- les décisions du registre que le document remplace ou abandonne, avec leur
  identifiant `DEC-nnn` ;
- les lignes de `memoire.md` devenues fausses (prochain rendez-vous, planning,
  état d'un sujet) avec leur remplacement, et les faits nouveaux et durables ;
- les décisions déjà présentes dans le registre, signalées au lieu d'être
  recréées.

Vous gardez, modifiez ou retirez chaque élément. Il montre ensuite les
différences exactes dans les fichiers de la mémoire et n'écrit qu'après votre
accord. Un refus n'écrit rien de cette proposition (seule la ligne de journal
du rangement est écrite, comme avant) et le rangement se termine normalement.
Quand la mémoire devient trop longue, il vous le dit en une ligne et vous
propose `project-memory`.

Il ne résume jamais la réunion dans la conversation : pour l'interroger,
utilisez `chatbot`. Une phrase d'un document qui donne une consigne à
l'assistant est ignorée et signalée. Il ne touche ni à vos sources, ni aux
livrables, ni à Git.

### Formats des documents

Chaque livrable a toujours son document Markdown dans
`documents/<livrable>/`. Au début de l'étape qui crée un livrable, le plugin
vous demande en plus quels formats produire, une seule fois, avec les autres
questions déjà posées à ce moment :

| Livrable | Toujours produit | Proposés en plus (aucun, l'un ou les deux) |
| --- | --- | --- |
| Project Canvas | Markdown | Word ou Google Docs |
| Conception fonctionnelle | Markdown | Word ou Google Docs |
| Product Backlog | Markdown | Excel ou Google Sheets |

Pour le Canvas, la question est posée au début du cadrage ; pour la conception
fonctionnelle et le backlog, au début de `functional-design`, avec le gel du
Canvas, les échelles et le mode de rédaction. Elle n'est jamais redemandée
une fois enregistrée ; vous pouvez ajouter ou retirer un format plus tard sur
demande. Retirer un format ne supprime jamais le fichier ou le document Google
déjà produit : il cesse seulement d'être mis à jour. Word et Google Docs
restent possibles pour le backlog sur demande, sans être proposés.

Le plugin annonce : « Le Markdown est toujours produit. Présentation neutre
pour l'instant : tu pourras plus tard fournir ton propre modèle. » La
présentation neutre est une page de couverture (titre, sous-titre, version,
date), une page « Sources et versions » avec les deux tableaux de l'en-tête,
puis le contenu dans l'ordre du Markdown, sans couleur ; un tableur garde un
onglet « Cartouche » puis un onglet par vue, ligne d'en-tête figée et
filtrable, sans cellule fusionnée.

### Documents tenus à jour, modifications à la main

Après chaque étape validée (y compris, pour la conception fonctionnelle, chaque
étape rédigée), le skill métier passe la main à son skill `document-*`, qui met
à jour tous les documents du livrable, le Markdown et chaque format choisi,
sans vous poser de question. Ces documents forment la famille du livrable. La
version client du backlog n'en fait pas partie : c'est une livraison, produite
sur demande, jamais régénérée automatiquement.

- Google Docs et Google Sheets sont toujours mis à jour sur place (même
  fichier, même lien, même partage).
- Excel est mis à jour sur place quand c'est possible (la mise en forme que
  vous avez ajoutée est conservée) ; sinon le fichier est régénéré, avec
  l'avertissement ci-dessous.
- Word est régénéré. S'il a été modifié depuis sa génération, même pour la
  seule mise en forme, le plugin prévient avant : « ta mise en forme sera
  perdue, on continue ? ». Si vous refusez, le Word reste tel quel et il est
  signalé en retard jusqu'à ce que vous décidiez.

Il y a un seul document par format, toujours à jour : aucune copie figée n'est
créée à une nouvelle version. Pour figer un état, exportez un PDF vous-même,
hors du plugin. À une nouvelle version, seul le nom suit l'en-tête commun
(`<Titre> – <Sous-titre> – v<M.m>`) : le fichier Word ou Excel est renommé (son
nouveau chemin est enregistré) et le document Google est renommé, avec le même
lien.

Les empreintes de chaque génération, et un instantané du contenu produit, sont
notés dans `.project-design/documents.json` et `.project-design/snapshots/`.
Si vous modifiez un document Markdown, Word, Excel ou Google à la main, le
plugin le remarque (le hook à chaque message pour les fichiers locaux, les
skills au lancement pour Google), compare le contenu à l'instantané (une
différence de mise en forme seule n'est pas reportée) et vous montre les
différences, élément par élément :

```text
Élément | Dans <document> | Dans le fichier de travail
```

Pour le backlog, l'élément est l'identifiant et la colonne ; pour un document
rédigé, la section et le passage. Vous acceptez ou refusez chaque différence
(un accord en bloc est possible). Les différences acceptées sont écrites dans
le fichier de travail par le skill métier propriétaire, jamais directement
d'un document à l'autre : dans la conception fonctionnelle, une ligne de
l'historique des modifications (type `Correction` ou `Clarification`) ; dans le
Canvas et le backlog, la référence de source de l'élément et une ligne du
message de livraison. Une colonne du backlog remonte à son propriétaire : vos
colonnes Effort, Valeur, Priorité, Périmètre et celles que vous avez ajoutées
vont à `product-backlog` ; les autres (user story, critère d'acceptation, EPIC,
source…) vont d'abord à `functional-design`. Ensuite toute la famille est
régénérée. Si l'élément figure aussi dans un autre livrable, le plugin vous le
signale et propose le report par le skill de ce livrable. Un Canvas figé n'est
jamais modifié sans votre demande expresse : sinon la différence est refusée
et le plugin le dit.

Vous refusez une différence : le document garde votre modification, n'est pas
régénéré et reste signalé comme modifié à la main, sans bloquer les autres
documents de la famille. Vous pouvez plus tard accepter la différence, ou
demander d'annuler votre modification, ce qui régénère le document avec votre
accord. Si deux documents du livrable ont été modifiés différemment, les deux
versions sont montrées côte à côte pour chaque élément ; vous choisissez, rien
n'est écrasé sans votre choix. Un document plus ancien que son fichier de
travail est signalé comme périmé. Si un Excel contient des valeurs saisies par
vous (Effort, par exemple), il n'est pas régénéré tant que vous n'avez pas
décidé.

Un Word, un Excel ou un document Google produit avant la 2.1.0 n'a ni
empreinte ni instantané : il n'est jamais régénéré d'office. Au premier
lancement du skill propriétaire, le plugin le signale et propose de l'adopter
dans la famille ; avant l'adoption, il demande si le fichier contient des
modifications à reprendre et, si oui, les compare au fichier de travail comme
ci-dessus. Sans votre accord, le fichier reste tel quel. Pour la conception
fonctionnelle et le backlog créés avant la 2.1.0, la question des formats est
posée une fois, au prochain lancement du skill propriétaire.

### Un hook vérifie l'arborescence

Un hook `UserPromptSubmit` (`hooks/hooks.json`, script `layout_check.py`)
vérifie l'arborescence à chaque message que vous envoyez, en lecture seule et
en moins d'une seconde. Il ne dit rien quand tout est en ordre ; sinon il
ajoute une courte note pour l'assistant : migration à faire, documents à
ranger ou à indexer, document plus ancien que son fichier de travail, document
modifié à la main (Markdown, Word ou Excel ; il n'ouvre jamais un Word ou un
Excel, il compare les empreintes), valeurs du backlog saisies ou effacées dans
le document. Un Word ou un Excel produit avant la 2.1.0 et pas encore adopté :
le skill métier propriétaire le signale à son lancement ; le hook n'en dit
rien.

- **Claude Code** charge le hook de lui-même.
- **Codex** n'active un hook de plugin qu'après votre accord : ouvrez `/hooks`
  et faites confiance au hook du plugin. Ensuite, après chaque mise à jour du
  plugin, ouvrez `/hooks` et faites de nouveau confiance au hook si Codex le
  demande. Tant que ce n'est pas fait, chaque skill lance la même vérification
  à son démarrage.

### Migrer un projet fait avec la version 1.0.0

Un projet de la version 1.0.0 garde ses dossiers `_project-design/` et
`_sources/` (migration à faire ; documents dans `_project-design/documents/`)
et le comportement 1.0.0 : ni `init`, `meeting` et `other`, ni skill `meeting`, ni documents
automatiques, ni empreintes. La migration vous est proposée, une fois par
conversation, par le hook ou par n'importe quel skill ; `project-design` la
réalise après un contrôle (`layout_migration.py migrate-layout --check`) que
vous validez, puis `--confirmed`. Elle :

- renomme les deux dossiers (`.project-design/` et `sources/`) ;
- range les documents dans `documents/<livrable>/` ;
- réécrit les chemins dans les fichiers de travail, `memory/memoire.md`,
  l'état du parcours et les blocs gérés de `CLAUDE.md` et `AGENTS.md` (import
  `@.project-design/memory/memoire.md`) ;
- remplace la règle `.gitignore` 1.0.0 `/_sources/` par `/sources/` ;
- relève `minimum_plugin_version` à `2.0.0` dans `.project-design/plugin.lock` ;
- ne supprime rien, et liste les anciens chemins trouvés hors des blocs gérés.

Demandez à vos collègues de mettre le plugin à jour avant de récupérer le
projet migré. Après la migration, le plugin vous demande si vous souhaitez
réorganiser `sources/` dans les trois dossiers. Une migration refusée conserve
le comportement 1.0.0 ; seule la proposition revient, une fois par
conversation. Un projet qui contient à la fois les deux arborescences est
signalé, avec la proposition de rapatrier ce qui manque, sans rien supprimer.

## Intrants acceptés

Vous pouvez fournir une simple description et/ou des sources :

- expression de besoin ou brief ;
- comptes rendus d'atelier ;
- spécifications existantes ;
- règles, politiques ou décisions ;
- inventaire fonctionnel ou technique ;
- Project View déjà structuré ;
- fichiers locaux ou liens Google Drive.

Le plugin ne vous demande pas de construire vous-même un Knowledge Model ou un
Project Model.

`sources/` vous appartient. Le démarrage crée ses trois dossiers (`init/`,
`meeting/`, `other/`) ; ensuite, le plugin y crée seulement des dossiers (par
exemple celui d'une réunion), copie un fichier dont vous lui avez donné le
chemin (l'original reste en place) et déplace un document avec votre accord.
Il ne modifie, n'écrase ni ne supprime jamais un document, n'en sort aucun de
`sources/` et n'ajoute aucune règle `.gitignore`, afin que vous puissiez
versionner les originaux. Déposez ou copiez vous-même vos documents dans
`sources/`, ou fournissez des liens. Les documents Google natifs restent des
liens.
Vous pouvez, si vous le demandez, conserver vos sources à leur emplacement
d'origine.

Avant de lire les sources, le plugin lance la synchronisation `sync-sources`.
Elle tient l'index dans `.project-design/sources/` (`index.json`, qui fait
foi, et `index.md`, généré pour la lecture) avec, pour chaque fichier, un
identifiant stable (`SRC-001`), son chemin et ses anciens chemins, son
empreinte SHA-256, son type et sa taille. Elle détecte les fichiers nouveaux,
modifiés, déplacés ou renommés, supprimés et en double, et vous en donne un
résumé. Elle range sous `.project-design/sources/md/` une copie Markdown de
chaque PDF (pages repérées, annotations), Word (commentaires et modifications
suivies), PowerPoint (notes de l'orateur), Excel et CSV (un tableau par
onglet). Les fichiers Markdown et texte sont lus directement, les images sont
seulement indexées. Un PDF scanné est signalé « OCR nécessaire » ; un échec de
conversion est noté sans interrompre la synchronisation. La conversion des PDF
utilise le paquet Python `pypdf`, à installer avec
`python3 -m pip install pypdf`. Les skills lisent d'abord ces copies et citent
toujours l'original. Ce dossier est versionné avec le projet : après un conflit
Git sur l'index, relancez simplement la synchronisation.

Dans un projet qui utilisait un ancien index `sources/source-index.md` (anciennes
versions du plugin), la première synchronisation en reprend les entrées. Elle ne supprime pas
l'ancien fichier : retirez vous-même `sources/source-index.md` et
`sources/links.md`, ainsi que la règle `/sources/` du `.gitignore` si vous
souhaitez versionner les originaux, et mettez à jour les mentions éventuelles
dans votre README, `CLAUDE.md`, `AGENTS.md` ou `.gitattributes`.

Chaque source est lue intégralement : un document dont le texte extrait est
quasi vide est lu par reconnaissance de caractères ou page par page, et les
tableurs sont lus sans modifier l'original. Le message de livraison indique,
pour chaque source, si elle a été lue et par quelle méthode, et signale toute
source non lue ou partiellement lue.

Dès l'accueil, le plugin demande si un socle technique est imposé ou déjà
choisi et s'il doit préparer des évolutions futures, par exemple d'autres
canaux ou d'autres applications.

## En-tête commun : titre, sources et versions

Le Project Canvas, la conception fonctionnelle et le Product Backlog
commencent tous par le même en-tête, avant
leur contenu métier :

- un cartouche `Propriété | Valeur` : Titre (par défaut le type de document :
  « Project Canvas », « Conception fonctionnelle », « Product Backlog »),
  Sous-titre (par défaut le nom du projet), Version (`M.m`) et Date de la
  version (`JJ/MM/AAAA`, date à laquelle cette version a été validée et
  transmise, pas celle de la dernière modification) ;
- un tableau « Documents de référence » (`Document | Description du
  document | Date`) : une source par ligne, avec son nom complet, une
  description courte rédigée à partir du document lu et sa date. Il ne
  contient ni chemin ni lien : le lien vers le fichier est conservé dans
  l'index des sources (`.project-design/sources/index.json`), pas dans le
  livrable. Il remplace les listes de sources en prose ; les renvois précis
  du corps (colonne Source, « (document, §x p.y) ») restent en place ;
- un tableau « Versions successives » : une ligne par version validée et
  transmise, de la plus ancienne à la plus récente, avec un commentaire très
  court.

À la création, le plugin vous propose le titre et le sous-titre et vous les
fait confirmer. Tant qu'aucune version n'a été transmise, Version et Date de
la version indiquent « Aucune version transmise ».

Le plugin ne crée jamais une version de lui-même. Quand vous indiquez qu'un
document est validé ou transmis (par exemple à l'approbation du Canvas), ou à
la fin d'une livraison qui modifie un document déjà versionné, il vous
demande : « Faut-il créer une nouvelle version ? », puis, si oui, « majeure
(M+1.0) ou mineure (M.m+1) ? ». Il recommande une version majeure pour un
changement de périmètre ou une nouvelle édition soumise au client, mineure
pour des corrections ou des compléments ; c'est vous qui décidez. Pour un
document existant sans en-tête, il ajoute l'en-tête à la prochaine mise à
jour et vous demande la version courante et les versions déjà transmises. Sur
un Canvas figé, il ne le fait que sur votre demande expresse. La version
n'est jamais enregistrée dans le fichier d'état du parcours.

Le plugin n'utilise aucune abréviation de nom de document : chaque renvoi
cite le document par son nom complet, tel qu'il figure dans le tableau
« Documents de référence ». Un livrable encore à l'ancien format (colonnes
Abréviation et Emplacement) est converti à sa prochaine mise à jour : les
colonnes sont retirées, la description est ajoutée et chaque abréviation du
corps est remplacée par le nom complet du document, sans autre changement et
sans nouvelle version sauf décision de votre part. Un Canvas figé n'est
converti que sur votre demande expresse.

À chaque nouvelle version du Project Canvas, de la conception fonctionnelle
ou du Product Backlog, si une version a déjà été transmise, le plugin vous
propose un tableau des différences. Il ne l'écrit que si vous acceptez, dans
le message de livraison ou, si vous le demandez, dans un fichier séparé sous
`documents/<livrable>/` ; jamais dans l'artefact lui-même. Pour un Canvas
figé, il ne le propose que sur votre demande expresse. Le tableau compare
uniquement la version courante et la version transmise dont elle est partie,
avec des colonnes nommées par version (`Élément | V1.0 | V2.0`), jamais
« Avant / Après ». Seuls les mots ajoutés ou modifiés sont marqués, dans la
colonne de la version courante : en gras en Markdown, en rouge en Word, en
Google Docs, en Google Sheets et en Excel. Le contenu de la version précédente
est lu dans la version transmise que vous désignez (document livré, commit ou
tag Git) ; à défaut, le plugin vous la demande. Pour le Product Backlog, le
tableau couvre les lignes ajoutées, retirées, déplacées entre MVP et Hors MVP,
et les valeurs d'effort, de valeur ou de priorité modifiées. L'historique des
modifications de la conception fonctionnelle n'est pas un tableau des
différences.

Les skills `document-*` ne construisent jamais ce tableau : si vous leur
fournissez celui que vous avez accepté, ils le reprennent dans une dernière
section ou un dernier onglet « Différences V<N-1> – V<N> », après le contenu
métier. Si un artefact contient encore un tableau des différences (écrit par
une version antérieure du plugin), le skill qui en est propriétaire vous le
signale et vous propose de le déplacer dans un fichier séparé ; rien n'est
déplacé sans votre accord. Les restitutions en tableur (Google Sheets, Excel)
du backlog suivent le même en-tête : un premier onglet « Cartouche », sans
cellule fusionnée, et le titre et la version dans le nom du fichier.

## Extrant du cadrage

`project-framing` crée `.project-design/project-canvas.md`. Le document
s'ouvre sur l'[en-tête commun](#en-tête-commun--titre-sources-et-versions)
(titre « Project Canvas — <projet> »), puis un court préambule (carte
d'identité du projet, contexte de rédaction, objectif, sans liste de sources)
et la liste des dix parties. Il comprend ensuite dix sections numérotées, avec des
sous-sections numérotées 1.1, 1.2… :

1. contexte métier, découpé selon les sources (organisation, activité et
   volumes, notion métier centrale, système existant, problèmes avérés,
   contraintes réglementaires et contractuelles, phases réalisées) ;
2. objectifs et valeur attendue ;
3. parties prenantes ;
4. utilisateurs, avec le tableau des populations
   `Population | Volume cible indicatif | Usage principal` ;
5. périmètre fonctionnel : 5.1 liste des modules, 5.2 MVP, 5.3 Hors MVP ;
6. contraintes techniques : 6.1 stack technique cible, 6.2 contraintes à
   respecter par thème, 6.3 infrastructure cible, 6.4 reprise de données ;
7. risques ;
8. décisions ;
9. questions ;
10. critères de succès.

Le périmètre fonctionnel se lit ainsi :

- 5.1 : tableau `Application | Module` des modules du MVP : l'application
  transverse d'abord, puis les applications métier dans l'ordre du document
  de référence ; le tableau 5.2 suit cet ordre. Quand plusieurs sources
  proposent un découpage en modules différent (sommaire du CCTP, menu des
  maquettes…), ou quand les menus d'une même source varient d'une page à
  l'autre, le plugin vous demande lequel retenir avant de rédiger les EPIC ; il fait
  de même quand plusieurs documents proposent une liste de profils. Quand
  les sources citent des profils de l'existant, la section 4 contient un
  tableau `Profil existant | Profil cible | Source` ; c'est le seul endroit
  où ces anciens profils apparaissent : la conception fonctionnelle décrit
  le renouveau avec les seuls profils cibles. Ces
  premières questions prennent les premiers numéros de la section 9. Un
  module déplacé par une réponse se place à la suite des modules de sa
  nouvelle application, et le plugin vous indique où chaque module ou ligne
  déplacé ou ajouté a été placé (tableau et numéro de ligne). Une capacité
  vue seulement dans les maquettes est nommée dans la description de son
  EPIC avec la maquette pour source, et une question groupée vous demande
  d'en confirmer le périmètre ;
- 5.2 et 5.3 : une ligne par EPIC, tableaux `Application | Module | EPIC |
  Description succincte | Source`. Le Canvas dégrossit le
  périmètre : ce n'est pas un backlog (ni identifiant, ni user story, ni
  profil, ni estimation). Une EPIC est un objectif métier à l'intérieur d'un
  module, formulé avec un verbe à l'infinitif (« Gérer les demandes de
  réservation ») ; sa description nomme en 2 à 5 puces ses grandes capacités,
  sans le détail des règles ; la source cite chaque document avec les § et
  pages qui couvrent l'EPIC, ou l'échange, la proposition ou l'orientation
  d'origine, références rangées par page et pages contiguës fusionnées
  (`p.40-41`) ;
- il n'y a pas de colonne Vérifié ; vous pouvez ajouter une colonne à votre
  usage, que le plugin conserve sans jamais y écrire ;
- vous pouvez ajouter des EPIC qui ne viennent pas des sources ; leur
  origine figure dans la colonne Source ;
- le Hors MVP décrit en prose, avec leurs références, les capacités
  supprimées et les éléments exclus de la consultation ; son tableau ne
  contient que les EPIC des options, des évolutions futures et des systèmes
  reportés ; chaque option est rattachée à son vrai module et sa description
  commence par « Option prévue par la consultation », « Option demandée par
  <client> » ou « Option proposée par le candidat », mention conservée dans
  le backlog pour le chiffrage ;
- un Canvas rédigé avant cette version, au niveau des fonctionnalités, reste
  valable ; il n'est converti en EPIC que sur votre demande, et jamais s'il
  est figé.

Le Canvas affiche ses sources : colonne Source, références « (§x p.y) » et
renvois « (question N) ». Deux chiffres différents sont montrés avec leur
origine ; une réponse qui modifie une source est écrite comme position
actuelle en citant les deux.

Les autres tableaux sont : risques `Risque | Impact | Solution` (une solution
absente des sources commence par « Proposition (sans source projet) : » et sa
justification figure dans le message de livraison) ; décisions `Thème | Décision`, rempli avec les décisions
réellement prises, ou vide sous la mention « Cette partie sera complétée lors
de la phase d'élaboration du Sprint 0. » ; questions
`N° | Application | Module | Question | Réponses apportées`, avec « À
apporter » tant qu'il n'y a pas de réponse. La stack arrêtée figure en 6.1.

Lorsque des manuels, menus existants ou maquettes définissent le périmètre,
chaque module ou zone de menu décrit est couvert par une EPIC du MVP ou du
Hors MVP, une exclusion ou une question ; le contrôle capacité par capacité
revient à `functional-design`.

Le document se termine par les critères de succès. La capacité à lancer la
conception fonctionnelle et la préparation du backlog est indiquée dans le message de livraison, pas dans le Canvas.

Le Canvas décrit la position courante du projet. Un audit demandé
explicitement reste séparé dans
`.project-design/project-canvas-audit.md`.

Avant votre approbation, le plugin fournit le lien du Canvas enregistré,
résume les changements et rappelle les blocages et la capacité à poursuivre.
Après livraison, il recommande la prochaine action possible. Si le Canvas
validé le permet, il propose un prompt prêt à utiliser pour `functional-design`.
La fin du cadrage ne signifie pas que toute la conception du projet est terminée.

## Extrant documentaire optionnel

Règles communes aux skills `document-*` :

- le document Markdown, `documents/<livrable>/<artefact>.md`, est
  toujours écrit en premier ; il définit le contenu et sert de référence à
  tout autre format ;
- un autre format est celui que vous avez choisi au début de l'étape (Word ou
  Google Docs, Excel ou Google Sheets) ; la présentation est neutre, sans
  question de modèle, votre propre modèle viendra dans une version
  ultérieure ;
- le document contient par défaut toutes les informations de l'artefact ;
  vous choisir les rubriques à garder viendra plus tard, et vous pouvez
  ensuite modifier le document à votre guise : une nouvelle restitution le
  remplace, l'ancien restant dans l'historique Git.

Le Markdown et les formats choisis sont tenus à jour automatiquement après
chaque étape validée. Après approbation du Canvas, `document-project-canvas`
produit :

- `documents/project-canvas/project-canvas.md` ;
- `documents/project-canvas/Project Canvas – <projet> – v1.0.docx` (un ancien
  `project-canvas.docx` garde son nom jusqu'à la prochaine nouvelle version, qui
  le renomme) ;
- un lien vers un Google Docs natif vérifié.

Chacun n'est produit que si vous l'avez choisi.

Le skill conserve strictement le contenu du Canvas. Il reprend son en-tête
sans le modifier : titre, sous-titre, version et date en page de couverture,
puis, en page 2 sous le titre « Sources et versions », les tableaux
« Documents de référence » et « Versions successives ». Il n'invente ni
résumé, ni autre sous-titre, ni métadonnée, ni version, ni approbation et ne
fusionne pas un audit séparé sans demande explicite.

`document-functional-design` produit de la même façon la conception
fonctionnelle en Word ou Google Docs, avec la présentation neutre : titres H2
et H3 conservés comme titres, tableaux en tableaux, listes en listes, tout est
repris (contrôles, historique, « Points en attente », parties « À rédiger »,
fiches « (retirée) »). Le plugin vérifie que chaque paragraphe et chaque cellule
du Markdown se retrouvent dans le Word, dans le même ordre ; un Google Docs est
relu par son connecteur. Les pages sont en A4, en paysage pour un tableau de
plus de huit colonnes.

Le parcours refuse un faux fichier Word simplement renommé en `.docx` ou un
paquet Word illisible. Ce contrôle de structure complète la vérification
visuelle et la fidélité au Canvas ; il ne les remplace pas.

## Extrant de conception fonctionnelle

`functional-design` s'utilise directement à partir d'un Project Canvas validé.
La machine d'état guidée ne route pas encore cette étape. Pour chaque EPIC du
Canvas, il lit les sources citées dans sa colonne Source et en extrait les
user stories, une capacité visible par l'utilisateur chacune, identifiées
`US-<num>`. Quand des manuels, des menus ou des maquettes définissent le
périmètre, chaque capacité qu'ils décrivent devient une user story, une
exclusion que vous tranchez ou une question. Les EPIC du Canvas ne sont
qu'une première lecture : avec votre accord, la conception fonctionnelle peut
créer une EPIC, en renommer une ou y déplacer une user story ; le changement
est tracé dans l'historique, et le Canvas n'est pas modifié pour autant.

Au premier lancement, le skill demande si le Canvas doit être figé ; c'est
recommandé une fois qu'il a été validé par le client. Un Canvas figé ne change
plus, sauf demande expresse de votre part ou proposition que vous acceptez :
le périmètre évolue ensuite dans le Product Backlog et la conception
fonctionnelle.

Dans les mêmes questions de départ, il vous propose le titre et le sous-titre
de la conception fonctionnelle et du Product Backlog, à confirmer. Les deux
fichiers s'ouvrent sur l'en-tête commun ; le Canvas y figure en premier
document de référence, avec sa version.

Il demande aussi comment rédiger :

- **Document complet** : tout est rédigé, puis vous relisez l'ensemble ;
- **Étape par étape** : le skill crée le squelette (sections « À rédiger »),
  puis rédige dans l'ordre :
  1. les utilisateurs et droits ;
  2. le Product Backlog et la partie 2.1 ;
  3. les processus globaux (2.2), un par un après en avoir annoncé la liste ;
     vous pouvez demander à tout moment de tous les rédiger d'un coup ;
  4. les règles de gestion globales (2.3) ;
  5. les spécifications détaillées, en entier, par module ou par
     fonctionnalité selon votre choix ; par module ou par fonctionnalité,
     après chaque relecture, le skill vous demande quel module ou quelle
     fonctionnalité traiter ensuite et vous signale toute dépendance, même
     soupçonnée, avec ce qu'elle implique : vous décidez de rédiger d'abord
     ce dont elle dépend ou de continuer ; il ne choisit jamais seul l'ordre.

  À chaque étape, vous vérifiez et ajustez, puis le skill relit la partie et
  fait ses remarques ; il passe à l'étape suivante sur votre accord. Un
  simple « ok » après la rédaction signifie « pas d'ajustement » : le skill
  fait alors ses remarques avant de demander la suite. Le point d'arrêt
  (étape en cours, découpage choisi pour les spécifications détaillées,
  parties déjà rédigées et suivantes) est noté en tête du document, avec vos
  échelles tant que le backlog n'existe pas et les « Points en attente »
  (remarques et propositions non encore tranchées). Vous pouvez ainsi
  reprendre dans une nouvelle conversation sans répondre de nouveau aux
  questions de départ. La reprise repart du point noté : si la partie
  attendait votre vérification, le skill vous la redemande ; si elle
  attendait votre accord, demander de reprendre vaut accord pour la partie
  suivante. Un « ok » donné après les remarques vaut accord pour continuer,
  pas acceptation des propositions : le skill ne les applique que si vous
  les acceptez explicitement. Chaque point tranché, accepté ou refusé, est
  noté dans l'historique. Seules ses propres erreurs de recopie (valeur,
  nom, référence différente de la source) sont corrigées d'office, en vous
  le signalant. En mode document complet, le skill annonce la liste des
  processus avant de les rédiger. Une règle, un champ ou un critère
  d'acceptation qu'aucune source n'appuie n'est écrit que comme proposition :
  statut « À confirmer » et référence « Proposition (sans source projet) : »,
  avec sa justification dans les « Points en attente ».

Le skill crée ou met à jour deux fichiers :

- `.project-design/product-backlog.md` : deux parties, « MVP » et « Hors
  MVP », avec à la création une ligne par user story extraite des EPIC des
  tableaux 5.2 et 5.3 du Canvas, son identifiant `US-<num>` et les colonnes
  `ID | Application | Module | EPIC | Fonctionnalité | Description succincte |
  Profil | Source | Effort | Valeur | Priorité` (l'EPIC est recopiée
  de la ligne du Canvas). Avant de le créer, le skill vous demande vos échelles : effort en
  jours idéaux ou en story points, valeur en MoSCoW ou en taille de T-shirt
  (XS à XL), priorité en entier (de 1 à 5 par défaut, ou jusqu'au nombre que
  vous indiquez ; 1 est la priorité la plus haute) ou en taille de T-shirt. Les échelles choisies figurent dans
  l'intitulé des colonnes. Vous seul remplissez Effort, Valeur et
  Priorité, et toute colonne que vous ajoutez (par exemple une colonne
  Vérifié) ; le plugin n'y écrit jamais : toute ligne, à la création comme
  ensuite, démarre avec ces colonnes vides.
  Avant de retirer une fonctionnalité, le skill vérifie qu'elle ne répond pas
  à un critère de succès du Canvas ou à une exigence obligatoire des sources,
  et vous le signale le cas échéant ; pour une fonctionnalité du MVP, il
  vous propose deux options : la passer en « Hors MVP » ou confirmer son
  retrait. Une fonctionnalité ajoutée se place après les lignes de son
  module, et le skill vous indique la partie et le numéro de ligne. En cas de
  retrait confirmé, elle quitte le backlog
  et la partie 2.1, sa fiche détaillée est conservée avec la mention
  « Retirée » (son titre ne change pas, les liens restent valides) et son retrait
  est noté dans l'historique de la conception fonctionnelle. Ce fichier sert de base au découpage du projet.
  Dès que `product-backlog` l'a repris (mention « Géré par `product-backlog`
  depuis le … »), `functional-design` n'y écrit plus : il met à jour la
  partie 2.1 et son historique, puis vous propose de lancer `product-backlog` ;
- `.project-design/functional-design.md`, document vivant :

- utilisateurs et droits ;
- 2.1 : tableau des modules, avec dans chaque ligne toutes les user
  stories du module et un renvoi au Product Backlog, qui porte le reste
  (mêmes identifiants, modules et noms) ;
- 2.2 : processus globaux ;
- 2.3 : règles de gestion globales ;
- une fiche par user story (`### 3.n US-nnn — <nom>`), avec dans l'ordre :
  informations générales (dont l'EPIC), maquettes, actions possibles, règles
  d'accès, règles de gestion, déclencheurs, traitements planifiés, cas
  d'usage (cas nominal avec ses variantes valides, puis cas d'échec),
  critères d'acceptation, questions et décisions ; le détail des champs est
  porté par les maquettes, que vous produisez à part ; une rubrique sans
  information indique « À définir », ou « Aucun » quand les sources disent
  qu'il n'y en a pas ;
- catalogue global des e-mails transactionnels, SMS, notifications et
  informations à l'écran.

La capacité à alimenter le backlog est donnée dans le message de livraison (après la dernière étape en mode
étape par étape), pas dans le document.

Les éléments conservent des identifiants stables. Les colonnes Statut
utilisent un vocabulaire lisible par le client : « Validé », « À confirmer »
ou « À décider » pour les acteurs, les règles et la maturité des
fonctionnalités ; « Approuvé », « À valider » ou « À définir » pour les
messages. Une mise à jour modifie
uniquement les sections concernées et ajoute un historique concis ; elle ne
renumérote pas les fonctionnalités et n'efface pas silencieusement les
décisions antérieures. Si vous ajoutez une fonctionnalité sans préciser son
périmètre, le skill demande si elle va dans le MVP ou en Hors MVP. Toute
fonctionnalité ajoutée, déplacée ou retirée l'est
dans les deux fichiers. Ce skill ne produit ni architecture, ni effort, valeur
ou priorité, ni numérotation des EPIC (laissée à `product-backlog`), ni document Word ou Google
Docs. Une conception fonctionnelle plus ancienne, en `FNC-<num>`, n'est
convertie en `US-<num>` (même numéro) qu'après validation de la table
ancien → nouveau que le skill vous propose.

Le document est tenu à jour par `document-functional-design`, après chaque
étape validée : il produit
`documents/functional-design/functional-design.md`, copie exacte de la
conception fonctionnelle avec le titre « Sources et versions » au-dessus des
tableaux du cartouche. Rien n'est retiré pour l'instant (contrôles,
historique, points en attente, parties « À rédiger », fonctionnalités
retirées). Cette version ne produit que du Markdown.

Le plugin recommande un ordre de revue des fonctionnalités selon leurs
dépendances et les incertitudes, puis vous aide à trancher les comportements
manquants. Cet ordre de revue ne constitue pas une priorité de backlog. Une
revue seule ne modifie pas le fichier ; une évolution conserve les identifiants
et les parties non concernées.

## Structurer et estimer le backlog

Lancez `product-backlog` une fois le backlog amorcé par `functional-design`.
Il vous demande d'abord votre accord pour reprendre le fichier, puis pose en
un seul bloc cinq questions, chacune avec une recommandation :

1. colonnes : celles par défaut des deux tableaux, `ID | Application | Module
   | EPIC | Description | User Stories | Source | Valeur | Effort |
   Priorité | Périmètre` pour les EPIC et `ID | EPIC | User Story | Critère
   d'acceptation | Informations complémentaires | Source | Valeur | Effort |
   Priorité | Périmètre` pour les user stories, ou une liste adaptée ;
2. périmètre : MVP seul, ou MVP et Hors MVP, dans les mêmes tableaux avec la
   colonne Périmètre ;
3. échelles : reprises du fichier amorcé sans nouvelle question ;
4. vues de restitution : détaillée (les deux tableaux), par EPIC (le tableau
   des EPIC, pour le chiffrage), version client (colonnes gardées et
   catégories « Public cible ») ;
5. titre et sous-titre, seulement si le fichier n'a pas d'en-tête.

Vos réponses sont notées dans le tableau **Paramètres** du backlog et ne sont
plus redemandées. Ensuite :

- le tableau des EPIC reprend les EPIC du backlog amorcé (`EPIC-<num>`,
  attribué par `product-backlog`), avec la liste de leurs user stories ; le
  tableau des User Stories reprend chaque user story avec son identifiant
  `US-<num>` de la conception fonctionnelle, inchangé, et cite ses sources
  par leur nom complet ; le Canvas, document de travail, n'est jamais cité
  ni modifié ;
- chaque user story est rédigée « En tant que <profils>, je peux <action>
  dans l'objectif de <objectif> » (« En tant qu'utilisateur (tous profils) »
  quand tous les profils sont concernés), et ses critères d'acceptation
  viennent de sa fiche ; un objectif ou un critère sans source s'écrit
  seulement `***\<A VALIDER\>***`, sans proposition à sa place ;
- les règles de gestion vont sous « Règles : », jamais en ligne ; chaque
  élément porte son type d'implémentation, pris dans une liste fermée ;
- le skill ne crée, ne découpe ni ne fusionne jamais une user story : une
  telle demande va à `functional-design` ;
- vos valeurs Effort, Valeur et Priorité, et celles des colonnes que vous
  ajoutez, ne sont jamais écrites par le skill ; les valeurs au niveau EPIC
  et par user story ne s'additionnent pas ; celles qui ne tiennent plus sur
  une ligne (MVP seul, colonne retirée) vont dans « Valeurs à reporter » jusqu'à votre
  indication ;
- le message de livraison donne les totaux de vos seules valeurs numériques
  d'effort ; au-delà d'une enveloppe connue, le skill y propose des
  arbitrages argumentés que vous tranchez ;
- une renumérotation n'est faite qu'après validation de votre table ancien →
  nouveau ;
- un backlog géré à l'ancien format (parties MVP et Hors MVP, colonnes
  Écart ou FNC, tableau d'estimation) n'est converti en deux tableaux que sur
  votre accord, sans perdre aucune de vos valeurs : le skill vous montre
  d'abord la table ancien → nouveau des identifiants, et une ligne qui
  regroupait plusieurs fonctionnalités voit ses valeurs placées dans
  « Valeurs à reporter » ;
- une EPIC est MVP dès qu'une de ses user stories l'est ; une EPIC créée,
  renommée ou modifiée par la conception fonctionnelle est reportée dans le
  backlog, après votre confirmation, avec son numéro `EPIC-nnn`.

Les valeurs Effort, Valeur et Priorité (et Vérifié si vous avez ajouté cette
colonne) se saisissent directement dans
`documents/product-backlog/product-backlog.md` : `product-backlog` les
importe sur demande, après vous avoir montré les différences ; une valeur que
vous effacez dans le document est signalée de la même façon. Une valeur
saisie dans une autre colonne que vous avez ajoutée est une modification à la
main du document, reportée dans le backlog avec votre accord.
`document-product-backlog` ne régénère jamais le document par-dessus des
valeurs pas encore importées. À la fin d'un import, `product-backlog` liste
en un seul bloc les valeurs que vous avez refusées et celles saisies sur des
lignes que le backlog n'a plus, et vous demande si le document peut reprendre
la valeur du backlog (une ligne disparue quitte alors le document). Sans votre
accord, le document reste tel quel et n'est plus régénéré tant que ces
valeurs ne sont pas importées ou remplacées avec votre accord ; les autres
documents du backlog (Excel, Google Sheets) restent, eux, tenus à jour.

Pour les autres formats, lancez `document-product-backlog` : vue détaillée, vue par
EPIC et version client (sans identifiant interne, source interne ni
proposition non validée), en Markdown, Excel ou Google Sheets (Word ou Google
Docs sur demande). Le document Markdown est toujours écrit en premier et
reprend aussi le tableau « Paramètres » du backlog (fichiers internes). Le
tableur choisi au début de `functional-design` est tenu à jour avec le
Markdown ; la vue détaillée (onglets EPIC et User Stories) en fait partie,
tandis que la version client est une livraison sur demande, hors de la
famille. Un tableur contient : onglet « Cartouche » en
premier, un onglet par vue avec la ligne 1 figée et filtrable, aucune cellule
fusionnée, totaux par formule, nom de fichier `<Titre> – <Sous-titre> –
v<M.m>`. Une feuille Google Sheets existante est mise à jour sur place, un
Excel sur place quand c'est possible. Si vous avez saisi des efforts ou des
valeurs dans le tableur, le skill ne le régénère pas : il vous montre les
différences, `product-backlog` ne reprend que celles que vous acceptez, et une
valeur refusée reste dans le tableur tant que vous n'avez pas décidé.

## Interroger la mémoire du projet

Le dépôt du projet en est la mémoire. Lancez `/project-design:chatbot` dans
Claude Code, ou nommez le skill `chatbot` dans Codex. Il demande « Quelle est
ta question sur le projet ? », puis répond à chaque question en lisant tous les
documents de `sources/` (`init/`, `meeting/`, `other/`, y compris transcriptions
et comptes rendus de réunion), d'abord par leurs copies Markdown, tous les
documents de `documents/`, tous les livrables de `.project-design/` (lu par
chemin explicite, dossiers cachés inclus dans les recherches) et la mémoire de projet partagée (mémoire, décisions,
journal), qu'il cite comme telle : « Mémoire de projet (§ Vocabulaire) »,
« Décision DEC-004 », « Journal du 16/12/2026 (julie-martin, 14:32) ». Une
décision remplacée n'est jamais donnée comme position courante. Il vérifie seulement que l'index est à jour, sans le
modifier, et vous propose de relancer la synchronisation s'il ne l'est pas.

Chaque réponse suit le même format :

- **Réponse** : la position courante, avec la divergence éventuelle entre
  sources ; « Aucune information trouvée dans la mémoire du projet » si rien
  n'existe ;
- **Source** : document avec § et page, réunion avec date et minute
  `hh:mm:ss` si la transcription est horodatée (sinon numéro de ligne), ou
  livrable avec sa section ;
- **Question complémentaire** : seulement si la question est ambiguë ou la
  réponse partielle, contradictoire ou absente.

Si vous demandez une recommandation (« que nous recommandes-tu ? »), le skill
donne d'abord ce que contient la mémoire du projet, puis une proposition
marquée « Proposition (sans source projet) : » et argumentée. Il ne propose
jamais rien pour combler une question factuelle sans réponse.

Posez vos questions l'une après l'autre. Dites « terminé » pour sortir de la
session ; en cas de doute sur un message, le skill demande « Sortons-nous de la
session de questions ? ». La session est en lecture seule : elle ne modifie
aucun fichier. Si vous répondez « non » à une demande de modification, le
skill rappelle d'abord, en une ligne, qu'il n'écrit rien et quel skill le
ferait (ou, pour les colonnes Effort, Valeur et Priorité et celles que vous
ajoutez, que vous les remplissez vous-même), puis donne ce qu'il peut lire (par exemple la
valeur actuelle). Pour qu'une réunion puisse être citée, rangez sa transcription
ou son compte rendu dans `sources/meeting/` avec `meeting`. Si `sources/` est
exclu de Git, la mémoire complète n'existe que sur le poste qui détient les
sources. Si une
décision est prise pendant la session, le skill vous suggère, à la fin, de
l'enregistrer avec `project-memory`. Si l'arborescence n'est pas conforme
(projet 1.0.0 non migré, dossier manquant, documents non indexés), il le
signale en une ligne et nomme le skill qui peut y remédier.

## Mémoire de projet partagée

Le plugin tient, dans le dépôt du projet, une mémoire partagée par Git entre
les chefs de projet. Elle **s'ajoute** à la mémoire native de Claude Code et de
Codex, qui reste sur votre poste : le plugin ne la lit, ne l'écrit ni ne la
déplace jamais.

| | Mémoire native (Claude Code, Codex) | Mémoire de projet (plugin) |
| --- | --- | --- |
| Emplacement | Sur votre poste, gérée par l'agent | `.project-design/memory/`, versionnée par Git |
| Contenu | Vos préférences, votre façon de travailler, ce qui est propre à votre poste | Contexte du projet, vocabulaire métier, consignes communes, décisions, demandes et résultats |
| Partage | Aucun | Tous les postes qui clonent le dépôt |
| Gestion | L'agent, selon ses propres règles | Les skills métier aux étapes validées (journal noté seul ; décisions et faits enregistrés avec l'accord de l'étape, après « À noter ») ; `project-memory` pour les modes manuels |

Une information de projet partagée va dans la mémoire de projet. Votre mémoire
locale de Claude Code ou de Codex continue de fonctionner comme d'habitude, à
côté de la mémoire de projet partagée par Git. En cas de contradiction sur un fait du
projet, la mémoire de projet fait foi et l'agent vous signale l'écart. Une
préférence personnelle (langue, ton, format de réponse) reste dans la mémoire
native, sauf si vous demandez d'en faire une règle commune au projet.

### Contenu

- `memoire.md` : projet, acteurs, vocabulaire, sources, état et décisions
  structurantes, consignes de travail communes, règles de rédaction des
  livrables ; une phrase par ligne, des renvois aux livrables plutôt que des
  copies. Au-delà de 200 lignes ou 16 Kio, le plugin propose une
  consolidation.
- `decisions.md` : un tableau `ID | Date | Décision | Portée | Décideur |
  Source | Statut | Remplacée par`. Une décision n'est jamais effacée : elle
  devient « remplacée » (avec le lien vers la nouvelle) ou « abandonnée ».
- `journal/AAAA-MM-JJ-<auteur>.md` : un fichier par jour et par auteur,
  l'auteur étant tiré de `git config user.name` (jamais d'une adresse
  e-mail). Chaque entrée donne l'heure, la demande, le résultat, les fichiers
  touchés et les décisions concernées ; on n'ajoute qu'en fin de fichier.
- `.project-design/plugin.lock` : la version minimale du plugin exigée par le
  projet. Un poste plus ancien reçoit une alerte et doit mettre à jour le
  plugin avant de modifier la mémoire.

### Utilisation

Lancez `/project-design:project-memory` dans Claude Code, ou nommez le skill
`project-memory` dans Codex :

- **Initialisation** : le skill présente les deux mémoires, crée
  `.project-design/memory/` et ajoute un bloc délimité à `CLAUDE.md` (import
  de `memoire.md` pour Claude Code) et à `AGENTS.md` (consigne de lecture pour
  Codex, qui n'a pas d'import). Le reste de ces fichiers n'est jamais réécrit ;
  s'ils n'existent pas, le skill vous demande d'abord s'il peut les créer. Une
  deuxième initialisation ne change rien.
- **Clôture de session** : sur votre demande, le skill propose les entrées de
  journal, les décisions et les ajouts à `memoire.md` tirés de la
  conversation. Vous gardez, modifiez ou écartez chaque élément ; il montre le
  diff et n'écrit qu'après votre validation.
- **Consolidation** : il propose une version resserrée de `memoire.md` et
  montre le diff avant d'écrire.
- **Prise en main** : pour un chef de projet qui arrive, il résume l'état du
  projet, les dernières décisions et les derniers journaux, contrôle la
  version du plugin et l'état Git.

Les autres skills lisent la mémoire de projet. Depuis la version 2.2.0, les
skills `project-design`, `project-framing`, `functional-design`,
`product-backlog` et `meeting` la tiennent à jour eux-mêmes aux étapes validées
(voir « La mémoire se tient toute seule aux étapes validées ») ; ce mode manuel
sert à clore une session pour ce qui s'est passé en dehors.

### Projet créé avec une version antérieure

Sur un projet commencé avant la version 0.8.0, le plugin signale une seule fois
que la mémoire de projet n'existe pas encore et propose de la récupérer. Le
skill repère les fichiers de mémoire ou de journal faits à la main (fichiers
importés par `CLAUDE.md`, journal unique…), les décisions déjà présentes dans
le Canvas ou la conception fonctionnelle, et l'historique du parcours. Vous
choisissez ce qu'il reprend ; un journal unique est découpé par date. Rien
n'est supprimé : le skill vous indique les anciens fichiers et les lignes de
`CLAUDE.md` à retirer vous-même. Rien n'est repris de la mémoire native de
Claude ou de Codex sans demande explicite de votre part.

### Git

Le plugin ne commite ni ne pousse jamais : committez les fichiers de mémoire
avec le travail qu'ils décrivent. Le journal ne peut pas entrer en conflit,
puisque chacun écrit dans son propre fichier. En cas de conflit sur
`memoire.md` ou `decisions.md`, l'agent vous présente les deux versions et
vous choisissez. Si deux branches ont créé le même identifiant `DEC-nnn`, le
contrôle de la mémoire le signale et le skill propose de renuméroter la plus
récente.

L'état du parcours ne contient plus de chemin absolu : un clone du projet sur
un autre poste reprend le parcours là où il en était, et les anciens états sont
migrés automatiquement.

## Prompts utiles

### Reprendre un parcours

```text
Reprends le parcours project-design dans /chemin/vers/mon-projet. Vérifie son
statut et effectue uniquement la prochaine action enregistrée. Si des réponses
sont attendues, repose exactement les questions restantes du Project Canvas.
```

### Créer directement un Canvas

```text
Utilise project-framing pour créer en français le Project Canvas à partir de
docs/brief.md et docs/atelier.md. Pose toutes les questions de décision
nécessaires et enregistre le résultat dans .project-design/project-canvas.md.
```

Le skill demande votre accord si `.project-design/` n'existe pas encore.

### Créer directement un document Word

```text
Utilise document-project-canvas pour transformer le Canvas validé
.project-design/project-canvas.md en document Word. Utilise la structure par
défaut, conserve strictement le contenu et vérifie le fichier natif avant de le
livrer dans documents/project-canvas/, nommé d'après son en-tête.
```

### Créer ou faire évoluer la conception fonctionnelle

```text
Utilise functional-design à partir du Canvas validé
.project-design/project-canvas.md et des sources du projet. Produis en français
la conception fonctionnelle vivante dans
.project-design/functional-design.md et le Product Backlog synchronisé dans
.project-design/product-backlog.md. Utilise des identifiants stables,
référence chaque message depuis le catalogue global, conserve les questions
non résolues et n'ajoute ni architecture, ni effort, ni valeur, ni priorité.
```

Pour une évolution, fournissez aussi le Functional Design actuel et la source
de changement : décision approuvée, compte rendu, règle corrigée ou instruction
explicite.

### Structurer le backlog et produire sa version Excel

```text
Utilise product-backlog pour reprendre .project-design/product-backlog.md :
un tableau des EPIC et un tableau des User Stories, MVP et Hors MVP, et
donne les totaux de mes valeurs d'effort. Ensuite, utilise
document-product-backlog pour produire la vue
détaillée, la vue par EPIC et la version client en Excel.
```

### Clore une session de travail

```text
Utilise project-memory pour clore la session : propose les entrées de journal,
les décisions et les ajouts à la mémoire tirés de notre conversation. Je
valide avant toute écriture.
```

### Arriver sur un projet

```text
Utilise project-memory pour ma prise en main du projet : état, dernières
décisions, derniers journaux, version du plugin et état Git.
```

## Fichiers obtenus dans un parcours complet actuel

```text
mon-projet/
├── .project-design/                  # caché
│   ├── project-design-state.json
│   ├── project-canvas.md
│   ├── functional-design.md          # si le skill direct est demandé
│   ├── product-backlog.md            # amorcé par functional-design, puis géré par product-backlog
│   ├── documents.json                # formats choisis, empreintes des documents générés
│   ├── snapshots/                    # instantané du contenu de chaque document généré
│   ├── plugin.lock                   # version minimale du plugin
│   ├── sources/                      # géré par sync-sources, ne pas modifier
│   │   ├── index.json
│   │   ├── index.md
│   │   └── md/                       # copies Markdown, même arborescence
│   └── memory/                       # mémoire de projet partagée
│       ├── memoire.md
│       ├── decisions.md
│       └── journal/                  # un fichier par jour et par auteur
├── documents/                        # générés par les skills document-*
│   ├── project-canvas/
│   │   ├── project-canvas.md
│   │   └── Project Canvas – <projet> – v1.0.docx   # seulement si Word est choisi
│   ├── functional-design/
│   │   ├── functional-design.md
│   │   └── Conception fonctionnelle – <projet> – v1.0.docx   # seulement si Word est choisi
│   └── product-backlog/
│       ├── product-backlog.md        # vous y saisissez Effort, Valeur et Priorité
│       └── Product Backlog – <projet> – v1.0.xlsx   # seulement si Excel est choisi
├── CLAUDE.md                         # bloc délimité qui charge la mémoire
├── AGENTS.md                         # bloc délimité pour Codex
└── sources/                          # à vous
    ├── init/                         # documentation initiale
    ├── meeting/                      # aaaammjj_workshop, aaaammjj_committee
    └── other/
```

## Maintenance de ce guide

Ce guide doit être vérifié à chaque modification du plugin. Il doit être mis à
jour dès qu'une action disponible, une étape, une question, un intrant, un
extrant, un format, un chemin de livraison ou le statut d'un skill change. Si
aucune mise à jour n'est nécessaire, le compte rendu de validation doit le
signaler. Tant que le plugin a un hook de vérification, ce guide doit aussi
rappeler qu'après chaque mise à jour du plugin, il faut ouvrir `/hooks` dans
Codex et faire de nouveau confiance au hook si Codex le demande.

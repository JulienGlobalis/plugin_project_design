# Design — Formats des documents et report des modifications

Date : 2026-12-24 — statut : à valider par l'utilisateur.

Premier de deux chantiers successifs. Le second (didacticiel d'accueil et
mémoire automatique) fera l'objet de sa propre spec et passera après celui-ci.

## Intention

L'utilisateur lit et retouche ses livrables dans le format de son choix
(Markdown, Word, Google Docs, Excel, Google Sheets). Le plugin doit :

- proposer, au début de chaque étape, les formats utiles à ce livrable, le
  Markdown étant toujours produit ;
- produire ces formats dans une présentation neutre, sans question de modèle ;
- repérer toute modification faite par l'utilisateur dans l'un de ces
  documents, proposer de la prendre en compte, puis la répercuter sur tous
  les autres documents du même livrable, sans jamais perdre une saisie.

Les skills `document-*` restent utilisés par le plugin seulement :
l'utilisateur ne les appelle pas directement et ne les voit pas dans la
présentation des skills (chantier 2).

## Dépendance

Ce chantier s'appuie sur la version 2.0.0 en cours d'implémentation
([spec 2.0.0](2026-12-23-source-folders-meeting-design.md)) :
`.project-design/`, `documents/<livrable>/`, régénération automatique du
Markdown après chaque étape validée, empreintes dans
`.project-design/documents.json` (`document_state.py`) et hook de
vérification à chaque message (`layout_check.py`). Il ne commence qu'une fois
la 2.0.0 terminée ; le plan sera écrit sur le code obtenu.

## Objectifs, non-objectifs, anti-objectifs

Objectifs :

- formats proposés par livrable (section 1), demandés au début de chaque
  étape avec les questions déjà posées (section 2) ;
- `document-functional-design` produit Word et Google Docs (section 4) ;
- une présentation neutre par défaut, sans question de modèle (section 3) ;
- repérage des modifications dans tous les documents produits (section 6) ;
- report d'une modification acceptée dans le fichier de travail, puis dans
  tous les documents du livrable, et signalement aux autres livrables
  concernés (section 7).

Non-objectifs (versions futures) :

- proposer à l'utilisateur de fournir son propre modèle ou de passer par un
  autre skill de mise en forme (la règle partagée existante reste valable si
  l'utilisateur le demande de lui-même, mais le plugin ne le propose pas) ;
- choisir les rubriques à garder dans un document ;
- texte d'accueil, présentation des skills, mémoire automatique (chantier 2).

Anti-objectifs (échec même si tout fonctionne) :

- une saisie de l'utilisateur (texte, valeur, colonne ajoutée) perdue ou
  écrasée sans son accord ;
- une modification reportée directement d'un document à un autre sans passer
  par le fichier de travail et son skill propriétaire ;
- un Canvas figé modifié sans demande expresse ;
- un skill métier qui apprend un format documentaire ;
- une question de formats posée deux fois pour le même livrable.

## Approches

- **Report des modifications.**
  - (a) Synchronisation directe d'un document à l'autre : rejetée, elle
    contourne le skill propriétaire, l'historique et les règles de gel.
  - (b) **Retenue :** la modification remonte au fichier de travail, par le
    skill métier propriétaire et avec l'accord de l'utilisateur, puis tous
    les documents du livrable sont régénérés depuis ce fichier.
- **Moment de la question des formats.**
  - (a) Une seule question au démarrage pour les trois livrables : rejetée,
    elle demande une décision trop tôt.
  - (b) **Retenue :** au début de chaque étape, avec les questions déjà
    posées à ce moment.
- **Repérage.**
  - **Retenu :** fichiers locaux (Markdown, Word, Excel) par le hook à chaque
    message, par empreinte ; Google Docs et Sheets au lancement d'un skill du
    plugin, par le connecteur, car le hook ne peut pas interroger Google.

## Conception

### 1. Formats proposés par livrable

| Livrable | Toujours produit | Proposés en plus (aucun, l'un ou les deux) |
| --- | --- | --- |
| Project Canvas | Markdown | Word, Google Docs |
| Conception fonctionnelle | Markdown | Word, Google Docs |
| Product Backlog | Markdown | Excel, Google Sheets |

Le Markdown est annoncé comme toujours produit, dans `documents/<livrable>/`.
Word et Google Docs restent possibles pour le backlog sur demande, sans être
proposés. Un format peut être ajouté ou retiré plus tard sur demande ; un
retrait ne supprime jamais un fichier ou un document Google déjà produit, il
arrête seulement sa mise à jour.

### 2. Question des formats

Posée une fois par livrable, au début de l'étape qui le crée, dans le bloc
de questions déjà existant :

- **Canvas :** à la place de la question actuelle de restitution (phase
  `awaiting_delivery` de `project-design`, ou début de `project-framing`
  appelé directement). La question de modèle (local, Drive, par défaut)
  disparaît.
- **Conception fonctionnelle et backlog :** dans le bloc de création de
  `functional-design` (gel du Canvas, échelles du backlog, mode de rédaction,
  titres), qui demande aussi les formats de la conception fonctionnelle et
  ceux du backlog.

Les questions existantes sont conservées telles quelles : gel du Canvas,
échelles d'effort, de valeur et de priorité, mode de rédaction, titres et
versions.

Le choix est enregistré dans `.project-design/documents.json`, par livrable
(formats choisis), à côté des empreintes de la 2.0.0. Il n'est jamais
redemandé tant qu'il existe. Le message annonce : « Le Markdown est toujours
produit. Présentation neutre pour l'instant : tu pourras plus tard fournir ton
propre modèle. »

Compatibilité : un projet qui avait choisi Word ou Google Docs avec un modèle
local, Drive ou par défaut garde ce choix et son modèle ; la migration de
l'état ne change rien pour lui.

### 3. Présentation neutre

C'est la structure par défaut de chaque skill documentaire : page de
couverture (titre, sous-titre, version, date), page « Sources et versions »
avec les deux tableaux du cartouche, puis le contenu dans l'ordre du
Markdown ; aucune couleur hors des mots marqués d'un tableau de différences ;
pour un tableur, les règles déjà définies (onglet « Cartouche », un onglet
par vue, ligne d'en-tête figée et filtrable, aucune cellule fusionnée).

### 4. `document-functional-design` en Word et Google Docs

Produits depuis le Markdown du livrable, avec la présentation neutre : titres
H2 et H3 conservés comme titres, tableaux en tableaux, listes en listes,
liens internes conservés quand le format le permet. Tout est repris : 
contrôles, historique, « Points en attente », parties « À rédiger », fiches
« (retirée) ». Vérification par script : chaque paragraphe et chaque
cellule du Markdown se retrouvent dans le Word, dans le même ordre ; un
Google Docs est relu par son connecteur. Pages A4, paysage pour un tableau de
plus de huit colonnes, comme pour le backlog.

### 5. Famille de documents et régénération

La **famille** d'un livrable est l'ensemble de ses documents produits : le
Markdown de `documents/<livrable>/` et chaque format choisi. Pour le
backlog, un tableur contient par défaut la vue détaillée (onglets EPIC et
User Stories, après l'onglet « Cartouche ») ; une autre vue demandée dans ce
même fichier en fait partie. La **version client** n'appartient pas à la
famille : c'est une livraison, produite seulement sur demande, jamais
régénérée automatiquement, et une modification faite dedans n'est pas
reportée. À chaque régénération décidée par la
2.0.0 (étape validée), toute la famille est régénérée, pas seulement le
Markdown.

Avant de régénérer un membre, le skill documentaire vérifie la famille
entière (section 6). S'il y a une modification non traitée, il s'arrête et
passe la main au report (section 7) ; rien n'est régénéré tant qu'elle n'est
pas traitée.

Mise à jour sur place, pour garder la mise en forme ajoutée par
l'utilisateur :

- **Google Docs et Google Sheets :** toujours sur place (même fichier, même
  lien, même partage), comme le fait déjà `document-product-backlog` pour
  Google Sheets ;
- **Excel :** sur place quand c'est possible (valeurs réécrites dans le
  classeur existant, mise en forme conservée) ; sinon régénération avec
  l'avertissement ci-dessous ;
- **Word :** régénéré. S'il a été modifié depuis sa génération, même pour la
  seule mise en forme, le skill prévient avant : « ta mise en forme sera
  perdue, on continue ? ». Sur refus, le Word reste tel quel et il est
  signalé comme en retard jusqu'à ce que l'utilisateur décide.

**Versions :** un seul document par format, toujours à jour ; aucune copie
figée n'est créée à une nouvelle version (méthode agile : le livrable
évolue). Pour figer un état, l'utilisateur exporte lui-même un PDF, hors du
plugin. À une nouvelle version, seul le nom suit le contrat de cartouche
(`<Titre> – <Sous-titre> – v<M.m>`) : le document Google est renommé (même
lien), le fichier Excel ou Word est renommé et son nouveau chemin enregistré
dans `documents.json`. Pour un tableau de différences, la version N-1 est
lue dans l'historique Git (commit ou tag de la livraison) ou dans
l'historique des révisions Google, sinon demandée, comme le prévoit déjà le
contrat de cartouche.

### 6. Repérage des modifications

À chaque génération, le skill documentaire enregistre dans
`.project-design/documents.json`, pour chaque membre de la famille :
l'emplacement (chemin ou lien), l'empreinte du fichier de travail et celle du
document (fichier local) ou l'identifiant de révision (document Google).
Il conserve aussi un **instantané** du contenu produit : le Markdown tel
qu'il a été généré, sous `.project-design/` (emplacement laissé au
constructeur). C'est la référence pour savoir ce que l'utilisateur a changé,
même quand le fichier de travail a évolué depuis.

- **Fichiers locaux** (Markdown, Word, Excel) : le hook de la 2.0.0 compare
  les empreintes à chaque message et signale un document modifié, sans
  lire son contenu. Les skills font la même vérification à leur lancement,
  pour le cas où le hook n'est pas actif (Codex).
- **Google Docs et Sheets :** au lancement d'un skill du plugin qui touche
  ce livrable, et avant toute régénération, le skill compare la révision
  actuelle à celle enregistrée, par le connecteur. Sans connecteur
  disponible, il le dit et ne régénère pas ce document.

Une empreinte changée ne suffit pas : le skill documentaire extrait le
contenu du document (texte, cellules) et le compare à l'instantané. Seul
l'écart de contenu est une modification à reporter. Un écart de mise en
forme seule n'est pas reporté ; il ne compte que pour l'avertissement Word
(section 5).

### 7. Report d'une modification

1. Le skill documentaire extrait les écarts et les présente par élément :
   `Élément | Dans <document> | Dans le fichier de travail`. Pour le
   backlog, l'élément est l'identifiant et la colonne ; pour un document
   rédigé, la section et le passage.
2. L'utilisateur accepte ou refuse chaque écart (un bloc d'accord possible).
3. Le skill métier propriétaire écrit les écarts acceptés dans le fichier de
   travail, avec ses règles habituelles : trace dans l'historique (type
   `Correction` ou `Clarification`), identifiants stables, colonnes réservées
   de l'utilisateur (Effort, Valeur, Priorité, colonnes ajoutées) reprises
   comme saisies de l'utilisateur. Le skill documentaire n'écrit jamais
   lui-même le fichier de travail.
   - `project-framing` pour le Canvas : un Canvas figé n'est modifié que sur
     demande expresse ; sinon l'écart est refusé et le dit.
   - `functional-design` pour la conception fonctionnelle.
   - Pour le backlog, chaque colonne remonte à son propriétaire.
     `product-backlog` écrit ses propres colonnes (Périmètre, Effort,
     Valeur, Priorité, colonnes ajoutées par l'utilisateur) par l'import
     déjà existant, élargi à tous les membres de la famille (Markdown,
     Excel, Google Sheets). Une colonne reprise de la conception
     fonctionnelle (user story, critère d'acceptation, EPIC, source…) part
     d'abord à `functional-design`, puis `product-backlog` resynchronise le
     backlog : la règle « une demande de changement de user story va à
     `functional-design` » et le contrôle `backlog_check.py
     --functional-design` restent inchangés.
4. Toute la famille est régénérée (section 5) et les empreintes et
   l'instantané mis à jour.

**Écart refusé :** le document garde la modification, il n'est pas
régénéré et reste signalé comme modifié à la main. L'utilisateur peut plus
tard accepter l'écart, ou demander d'annuler sa modification, ce qui
régénère le document avec son accord.

**Deux membres modifiés différemment :** les deux versions sont montrées
côte à côte pour chaque élément concerné ; l'utilisateur choisit. Rien n'est
écrasé sans son choix.

**Autres livrables :** quand un écart accepté touche un élément présent
dans un autre livrable (une user story renommée dans le backlog et dans la
conception fonctionnelle, une EPIC du Canvas), le skill le signale et
propose le report par le skill propriétaire de cet autre livrable, qui
applique ses propres règles. Le Canvas figé n'est jamais touché sans demande
expresse.

### 8. Projets créés avant la 2.1.0

- Un Word, un Excel ou un document Google produit avant la 2.1.0 n'a ni
  empreinte ni instantané : il n'est jamais régénéré d'office. Au premier
  lancement du skill propriétaire, le plugin le signale et propose de
  l'adopter dans la famille ; avant l'adoption, il demande à l'utilisateur
  si le fichier contient des modifications à reprendre et, si oui, les
  compare au fichier de travail selon la section 7. Sans accord, le fichier
  reste tel quel et signalé, une fois par conversation.
- Pour un livrable dont l'étape de création est passée (conception
  fonctionnelle, backlog), la question des formats est posée une seule fois,
  au prochain lancement de son skill propriétaire, puis enregistrée.
- Le choix de restitution du Canvas déjà enregistré dans l'état du parcours
  est repris tel quel dans `documents.json`.

### 9. Contrat partagé

Le Shared Document Model reçoit une section « Famille de documents et report
des modifications » qui définit la famille, la régénération, le repérage et
le report sans mutation directe. C'est une évolution d'une fondation stable,
décidée ici explicitement par l'utilisateur. Les trois skills documentaires
et les trois skills métier y renvoient.

### 10. Versions et documentation

- Plugin `2.1.0`. Méthodologies incrémentées : `project-design`,
  `project-framing`, `functional-design`, `product-backlog`,
  `document-project-canvas`, `document-functional-design`,
  `document-product-backlog`.
- Guide utilisateur, README (EN/FR), vue d'architecture, CHANGELOG,
  `PROJECT_CONTEXT.md`, recettes manuelles des skills concernés.
- Tests : formats enregistrés par livrable et jamais redemandés ; ancien
  choix Word ou Google Docs avec modèle conservé ; vérification Word de la
  conception fonctionnelle ; empreintes et instantané par membre ; hook qui
  signale un Word ou un Excel modifié ; écart de contenu contre écart de
  mise en forme ; refus qui bloque la régénération sans rien écraser ; deux
  membres modifiés différemment.
- Rejeu ciblé court : choix des formats pour les trois livrables ;
  modification dans un Word puis dans un Excel, report et régénération de la
  famille ; refus ; Canvas figé.

## Décisions validées par l'utilisateur (2026-12-24)

- Formats par livrable selon la section 1 ; Markdown toujours produit et
  annoncé ; présentation neutre, modèles et autres skills plus tard.
- `document-*` utilisés par le plugin seulement.
- Question des formats au début de chaque étape, avec les questions déjà
  posées, qui sont toutes conservées.
- Report d'une modification dans toute la famille ; un autre livrable
  concerné est signalé et le report proposé ; Canvas figé jamais touché sans
  demande expresse.
- Mise à jour sur place pour Google Docs, Google Sheets et Excel quand c'est
  possible ; avertissement avant de régénérer un Word modifié.
- Deux chantiers successifs, celui-ci d'abord (2.1.0), après la 2.0.0.
- Un seul document par format, mis à jour sur place, sans copie figée à une
  nouvelle version ; pour figer, l'utilisateur exporte un PDF.

## Choix du concepteur

- Le choix des formats est enregistré dans `.project-design/documents.json`
  plutôt que dans l'état du parcours ou dans l'artefact, parce qu'il concerne
  les documents et non le contenu métier, et qu'il doit valoir pour les
  trois livrables, y compris hors du parcours guidé.
- Un instantané du contenu généré sert de référence pour isoler la
  modification de l'utilisateur quand le fichier de travail a aussi changé.
- Un écart refusé bloque la régénération du document concerné plutôt que de
  l'écraser.
- Le skill documentaire lit les formats et le skill métier écrit le fichier
  de travail : aucun skill métier n'apprend un format.
- Colonnes du backlog : chaque colonne remonte à son skill propriétaire
  (section 7), selon les règles existantes de `product-backlog`.
- Version client du backlog hors de la famille (section 5).
- Renommage du document à une nouvelle version, pour garder la règle de nom
  du contrat de cartouche (section 5).
- Projets antérieurs : adoption des documents existants seulement sur
  accord, question des formats au prochain lancement du skill (section 8).

## Laissé au constructeur

- emplacement et forme de l'instantané ;
- schéma exact de `documents.json` et sa migration depuis la 2.0.0 ;
- bibliothèque et méthode de mise à jour sur place d'un Excel, et repli ;
- extraction du texte d'un Word et d'un Google Docs pour la comparaison ;
- découpage du script de vérification (extension de `backlog_check.py` ou
  script commun) ;
- texte des messages, dans la langue de l'utilisateur.

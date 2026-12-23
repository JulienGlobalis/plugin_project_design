# Design — Canvas au niveau EPIC et backlog en deux tableaux

Date : 2026-12-23 — statut : approuvé le 2026-12-23.

## Intention

Alléger le Project Canvas : le périmètre fonctionnel (5.2 MVP, 5.3 Hors MVP)
descend au niveau EPIC et non plus fonctionnalité, car l'inventaire des
fonctionnalités occupait l'essentiel du temps de cadrage. Le détail des
fonctionnalités passe à `functional-design`. Les EPIC du Canvas deviennent
les EPIC de départ du backlog, que `product-backlog` gère ensuite. Le
backlog Markdown complet devient plus lisible : un tableau des EPIC et un
tableau détaillé des user stories, MVP et Hors MVP dans les mêmes tableaux.

## Objectifs, non-objectifs, anti-objectifs

- **Objectifs :** Canvas plus court ; un même fil EPIC du cadrage au
  chiffrage ; backlog en deux tableaux ; user stories au format « En tant
  que … je peux … dans l'objectif de … ».
- **Non-objectifs :** conception technique (hors du plugin) ; nouveaux
  formats documentaires ; changement de la section 6 du Canvas.
- **Anti-objectifs :** perdre une valeur saisie par l'utilisateur (Vérifié,
  Valeur, Effort, Priorité) ; perdre le lien entre une user story et sa
  fonctionnalité ; écrire dans un Canvas figé ; réécrire en silence un
  artefact à l'ancien format.

## Contraintes

- Orientation commune, contrat de cartouche 0.5, modèle documentaire commun
  inchangés.
- Le Canvas reste un document de travail : `product-backlog` ne le lit ni ne
  le cite ; les EPIC lui arrivent par le backlog amorcé.
- Scripts en `python -I`, bibliothèque standard ; aucun commit ni push.
- Intégré à la version 1.0.0, pas encore commitée.

## Approches considérées

| Sujet | Options | Retenue |
|---|---|---|
| Rôle des EPIC du Canvas | A : EPIC de départ du backlog, gérées ensuite par `product-backlog` ; B : simple résumé, `product-backlog` refait ses EPIC | A (utilisateur) : un seul découpage du cadrage au chiffrage |
| Lien user story → fonctionnalité sans colonne FNC | Identifiant dérivé `US-012.1` ; référence dans la cellule Source ; `US-<num>` défini par `functional-design` comme numéro de fonctionnalité | `US-<num>` défini dans la conception fonctionnelle et repris tel quel dans le backlog (utilisateur) |
| MVP et Hors MVP dans le backlog | Deux parties ; un seul tableau avec colonne Périmètre | Un seul tableau, colonne Périmètre après Priorité (utilisateur) |

## Décisions de l'utilisateur

### Canvas (`project-framing` 0.19)

- Le Canvas dégrossit le périmètre ; ce n'est pas un backlog. Section 5 :
  exactement trois tableaux — 5.1 modules, 5.2 EPIC MVP, 5.3 EPIC Hors MVP —
  sans identifiant, sans user story, sans profil, sans colonne de valeur
  (Effort, Valeur, Priorité) ni estimation.
- 5.1 Liste des modules inchangée ; la phrase sous le tableau parle du détail
  des pages « de chaque EPIC ».
- Avant le tableau 5.2, seul le paragraphe sur la colonne Vérifié reste ; les
  paragraphes sur les profils et les regroupements disparaissent.
- 5.2 MVP et 5.3 Hors MVP : une ligne par EPIC, colonnes
  `Application | Module | EPIC | Description succincte | Source | Vérifié`.
- EPIC : un objectif métier à l'intérieur d'un module, verbe à l'infinitif
  (« Gérer les demandes de réservation ») ; un module a une ou plusieurs EPIC.
- Description succincte : 2 à 5 puces nommant les grandes capacités, sans le
  détail des règles.
- Source : les § et pages qui couvrent l'EPIC.
- 5.3 : options, évolutions et systèmes reportés au niveau EPIC ; puce
  « Option … » conservée ; paragraphes des retraits et exclusions conservés.

### `functional-design` (0.16)

- Les fonctionnalités deviennent des user stories identifiées `US-<num>`,
  qui remplacent `FNC-<num>` partout : inventaire 2.1, fiches de la section 3
  (`3.1 US-001 — Déposer une demande`), erreurs (`ERR-US-001-01`),
  historique, acteurs.
- Extrait les user stories de chaque EPIC du Canvas à partir des sources
  de sa colonne Source, une capacité visible par l'utilisateur par user
  story, et porte désormais le contrôle d'exhaustivité (toute capacité des
  manuels ou maquettes devient une user story, une exclusion ou une
  question).
- Le backlog amorcé : une ligne par user story, `ID` = `US-<num>`, et une
  colonne EPIC copiée de la ligne du Canvas.
- Inventaire 2.1 : toujours une ligne par module, listant ses `US-<num>`.
- Fiche d'une user story (section 3, `### 3.n US-nnn — <nom>`), dans cet
  ordre : Informations générales (identifiant, nom, module, EPIC, objectif,
  acteurs, maturité, prérequis, dépendances, traçabilité) ; Maquettes
  (références des écrans avec leur source) ; Actions possibles ; Règles
  d'accès (`Action | Profils autorisés | Condition`) ; Règles de gestion
  (`ID | Règle | Champ ou action concerné | Moment | Source`, contraintes sur
  les champs et vérifications à la validation, `RG-US-NNN-NN`) ;
  Déclencheurs (`Événement | Envoi | Destinataires | Message`, notifications,
  e-mails, SMS) ; Traitements planifiés (`Traitement | Fréquence | Effet |
  Source`) ; Cas d'usage (cas nominal en étapes numérotées, variantes
  valides incluses, puis cas d'échec `ID | Condition | Traitement | Retour
  visible | Message`, `ERR-US-NNN-NN`) ; Critères d'acceptation
  (`AC-US-NNN-NN`, repris par la colonne « Critère d'acceptation » du
  backlog) ; Questions et décisions.
- Supprimés de la fiche : « Interfaces et champs » (tableau des champs,
  identifiants `UI-` et `FLD-`) — le détail des champs est porté par les
  maquettes, que l'utilisateur produit à part (par exemple avec Claude
  Design) ; « Messages » (envois dans Déclencheurs, messages d'écran dans les
  cas d'échec ; le catalogue 4.1 `MSG-NNN` reste) ; « Scénarios alternatifs
  valides » (dans Cas d'usage).
- Rubrique sans information : « À définir », ou « Aucun » quand les sources
  disent explicitement qu'il n'y en a pas.
- Rédaction de la section 3 : les trois découpages actuels restent (section
  entière, par module, par fonctionnalité). Par module ou par fonctionnalité,
  une fois la relecture d'une partie faite, le skill demande quel module ou
  quelle fonctionnalité traiter ensuite. S'il voit une dépendance ou en
  soupçonne une (par exemple une user story qui s'appuie sur une autre pas
  encore rédigée), il la signale avec ce qu'elle implique, et l'utilisateur
  décide : rédiger d'abord les parties dont elle dépend, ou continuer en
  connaissance de cause. Le skill ne choisit jamais seul l'ordre.

### `product-backlog` (0.3)

Un seul tableau EPIC et un seul tableau User Stories ; MVP et Hors MVP dans
les mêmes tableaux.

```markdown
## EPIC
| ID | Application | Module | EPIC | Description | User Stories | Source | Vérifié | Valeur | Effort | Priorité | Périmètre |

## User Stories
| ID | EPIC | User Story | Critère d'acceptation | Informations complémentaires | Source | Valeur | Effort | Priorité | Périmètre |
```

- Tableau EPIC : la colonne User Stories liste les user stories de l'EPIC
  (`• US-012 Créer une demande`), à la place d'un nombre.
- Tableau User Stories : la colonne EPIC (`EPIC-003 Gérer les demandes de
  réservation`) précède la colonne User Story.
- User Story : « En tant que <profils ou tous>, je peux <action> dans
  l'objectif de <objectif> ». La colonne Profils disparaît.
- Colonne Objectif renommée « Critère d'acceptation » ; elle reçoit les
  critères d'acceptation, qui sortent d'« Informations complémentaires ».
- Identifiants : `EPIC-<num>`, attribué par `product-backlog`, et
  `US-<num>`, repris tel quel de la conception fonctionnelle ; stables,
  jamais réutilisés.
- `product-backlog` ne crée, ne découpe ni ne fusionne jamais une user
  story : la demande va à `functional-design`. Il gère les EPIC, la
  formulation « En tant que … », les critères d'acceptation repris de la
  fiche, le périmètre et les valeurs de l'utilisateur.
- Périmètre : `MVP` ou `Hors MVP`, colonne après Priorité.
- Retirés : question d'orientation EPIC/US, colonnes Profils, Écart et FNC,
  question sur l'expression de besoin initiale et légende des écarts,
  story points proposés et justification, tableau « Estimation par EPIC ».
- Valeurs au niveau EPIC dans le tableau EPIC, par user story dans le
  tableau User Stories ; elles ne s'additionnent jamais.

### `document-product-backlog` (0.3)

- Vue « Détaillée » : les deux tableaux. Vue « Par EPIC » : le tableau EPIC.
  Version client inchangée dans son principe.

## Choix laissés au constructeur (marqués comme tels)

- **Lien avec la conception fonctionnelle :** même identifiant `US-<num>`
  des deux côtés ; la cellule Source cite la fiche
  (`• Conception fonctionnelle (§3.1)`). La resynchronisation s'appuie sur
  l'identifiant.
- **Formulation :** `product-backlog` compose « En tant que <profils ou
  tous>, je peux <action> dans l'objectif de <objectif> » à partir de la
  fiche (acteurs, nom, objectif). Un objectif non défini s'écrit seulement
  `***\<A VALIDER\>***` (gras italique, chevrons échappés pour ne pas être
  lus comme une balise HTML) ; aucune proposition n'est rédigée à sa place
  (décision de l'utilisateur).
- **Conception fonctionnelle existante en `FNC-<num>` :** conversion
  `FNC-<num>` → `US-<num>` (même numéro) proposée avec la table ancien →
  nouveau, appliquée seulement sur accord ; un backlog géré dont une user
  story regroupait ou découpait des fonctionnalités est signalé et réaligné
  sur accord, sans perdre une valeur.
- **Ordre des lignes :** MVP d'abord puis Hors MVP, chaque partie dans
  l'ordre des modules de la 5.1 ; user stories dans l'ordre du tableau EPIC.
  Une renumérotation validée numérote dans cet ordre.
- **Question « MVP seul » :** conservée ; « MVP seul » n'écrit pas les
  lignes Hors MVP, listées dans le paramètre « Fonctionnalités non
  reprises ».
- **Estimation :** plus de proposition de story points ni d'élément de
  référence ; totaux des seules valeurs numériques de l'utilisateur ;
  arbitrages face à l'enveloppe budgétaire dans le message de livraison,
  quand l'enveloppe est connue.
- **Backlog amorcé :** garde ses deux parties MVP et Hors MVP côté
  `functional-design` ; la reprise les fusionne en un seul tableau.
- **Compatibilité :** un Canvas au niveau fonctionnalité reste accepté par
  `functional-design`, qui l'amorce comme avant (colonne EPIC vide, à
  remplir par `product-backlog`) ; `project-framing` ne le convertit que sur
  demande, jamais s'il est figé. Un backlog géré à l'ancien format est
  converti au prochain passage de `product-backlog`, sur accord, sans perdre
  une valeur ; une valeur qui ne trouve pas de cellule va dans « Valeurs à
  reporter ».
- **Colonnes masquables au rendu :** Source seulement (Écart et FNC
  n'existent plus).
- **Mise à jour :** exemple Démo, `backlog_check.py`, tests de contrat,
  checklists, guide utilisateur, README, vue d'architecture, recettes
  manuelles, CHANGELOG et contexte du projet.

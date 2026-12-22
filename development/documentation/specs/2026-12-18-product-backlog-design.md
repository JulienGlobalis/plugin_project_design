# Design — skills `product-backlog` et `document-product-backlog`

Date : 2026-12-18 — statut : approuvé le 2026-12-18.

## Intention

Transformer le backlog amorcé par `functional-design` en un Product Backlog
complet (EPIC, User Stories, estimation proposée, vues de restitution), sur
la méthode éprouvée sur un projet client réel, puis le restituer en
Markdown, Google Sheets, Excel, Word ou Google Docs. Aucun contenu du projet
de référence n'entre dans le plugin : les exemples sont fictifs.

## Objectifs, non-objectifs, anti-objectifs

- **Objectifs :** construire, harmoniser et proposer une estimation du
  backlog ; garder les valeurs de l'utilisateur intactes ; offrir trois vues
  (détaillée, par EPIC, client) dans cinq formats.
- **Non-objectifs :** sprint planning, releases, conception technique,
  priorisation automatique.
- **Anti-objectifs :** écrire dans Effort, Valeur ou Priorité ; inventer une
  source, un critère d'acceptation ou une estimation ; fusionner une
  cellule ; trier par priorité ; créer une version sans décision de
  l'utilisateur.

## Contraintes

- Orientation commune (`shared/core-orientation/`) : faits sourcés,
  propositions marquées « Proposition (sans source projet) : ».
- Cartouche 0.3 (`shared/document-header/`) : le § 6 de la demande
  (`Document | Date`, abréviation entre parenthèses, rouge en Markdown) est
  remplacé par les contrats 0.10.0 et 0.3 déjà validés : tableau `Document |
  Description du document | Date`, nom complet, gras en Markdown, rouge
  `#C00000` ailleurs.
- Modèle documentaire commun : flux à sens unique artefact → document.
- Scripts en `python -I`, bibliothèque standard, aucun chemin absolu ni nom
  d'utilisateur, aucun commit ni push.

## Approches considérées

| Approche | Compromis | Retenue |
| --- | --- | --- |
| EPIC et US possédées par `product-backlog`, inventaire 2.1 par module | Un seul propriétaire par niveau, rôle de l'analyste fonctionnel inchangé | **Oui** |
| EPIC dans l'inventaire 2.1 (comme le projet de référence) | Plus proche du réel, mais `functional-design` découpe en EPIC | Non |
| Synchronisation à double écriture (les deux skills écrivent le backlog) | Simple au début, conflits et divergences ensuite | Non |
| Un seul écrivain par fichier, resynchronisation depuis 2.1 et l'historique | Plus de règles, aucune divergence | **Oui** |
| Reprise des valeurs d'un tableur par `document-product-backlog` | Pratique, mais flux inverse interdit | Non |
| Reprise par `product-backlog`, sur demande | Respecte le sens unique | **Oui** |
| Générateur de fichiers embarqué | Contrôle total, mais code lourd à maintenir | Non : outils natifs de la plateforme, plus un script de vérification |

## Décisions de l'utilisateur (2026-12-18)

1. `product-backlog` seul définit les EPIC ; l'inventaire 2.1 reste par
   module.
2. Un seul écrivain par fichier (voir Synchronisation).
3. Le tableur est optionnel et produit seulement sur demande. La reprise des
   valeurs saisies dans un tableur n'existe que si un tableur a été produit,
   et seulement sur demande ; elle appartient à `product-backlog`.
4. Colonnes et positions proposées acceptées, `Module` visible.
5. Question 7 de création : voir Points ouverts.
6. Toute renumérotation (FNC, EPIC, US) est proposée avec une table ancien →
   nouveau et faite seulement après validation de l'utilisateur, quel que
   soit l'état des versions transmises (avertissement si une version a déjà
   été transmise). Les FNC restent renumérotées par `functional-design`.
7. Test Google Sheets autorisé dans le Drive, feuille supprimée ensuite.
8. Le Canvas est un document de travail : il n'évolue plus dès que la
   conception fonctionnelle ou le backlog commence. `product-backlog` ne le
   modifie jamais et ne propose aucune modification ; il ne le cite pas comme
   source ni dans les documents de référence (les lignes citent les sources
   réelles). Un élément qui ne vient que du Canvas est signalé pour retrait
   ou proposition.
   `functional-design` garde sa question de gel : le Canvas ne change que
   sur demande explicite de l'utilisateur.

## Artefact `_project-design/product-backlog.md`

```
# Product Backlog — <projet>
cartouche (contrat 0.3)
préambule court, puis **Paramètres** (Paramètre | Valeur) :
  géré par product-backlog depuis le <date> ; repère de synchronisation
  orientation (EPIC | US) ; périmètre (MVP | MVP et Hors MVP)
  colonnes retenues et colonnes masquables ; échelles
  ordre constant des profils, des types d'implémentation et des sources
  expression de besoin initiale et légende d'écart (si retenu)
  élément de référence à 1 point (si story points proposés)
  publics cibles (catégorie → profils) et colonnes de la version client
  coefficients de charge et enveloppe (si fournis)
  règles par défaut désactivées ou adaptées
## MVP
## Hors MVP                (si retenu)
## Estimation par EPIC     Module | EPIC | Nb d'éléments | Effort (<échelle>) |
                           Story points proposés | Justification | Hypothèses / commentaire
                           + Total ; jamais additionné avec l'effort ligne à ligne
## Valeurs à reporter      (seulement si nécessaire)
```

- **Colonnes par défaut :** `ID | Application | Module | EPIC | Profils |
  User Story | Objectif | Informations complémentaires | Écart | FNC | Source
  | Valeur | Effort | Priorité`. `Écart`, `FNC` et `Source` sont masquables
  au rendu (masquées, jamais supprimées). `Vérifié` seulement s'il existe
  dans le fichier amorcé. Le contenu des colonnes suit le § 3 de la demande.
- **Orientation EPIC :** une ligne par EPIC, ID `EPIC-nnn`, User Story en
  puces portant chacune son `US-nnn`. **Orientation US :** une ligne par US,
  EPIC répétée à chaque ligne. Le changement d'orientation se fait sur
  demande, sans perte de valeur.
- **Identifiants :** `EPIC-nnn` et `US-nnn` attribués par `product-backlog`,
  stables, jamais réutilisés ; `FNC-nnn` restent ceux de `functional-design`.

## Questions à la création

Un seul bloc, chacune avec une recommandation argumentée : orientation ;
colonnes ; périmètre ; échelles (reprises du fichier amorcé sans redemander) ;
vues de restitution et formats ; titre et sous-titre (seulement si le fichier
n'existe pas) ; expression de besoin initiale et marquage des écarts (point
ouvert). Les réponses vont dans **Paramètres** et ne sont plus redemandées.

## Méthode

Le § 2 de la demande devient le comportement par défaut, chaque règle étant
désactivable par paramètre : hiérarchie Application > Module > EPIC > FNC >
US, verbes à l'infinitif ; modules types proposés, jamais imposés ; ordre
constant dans une EPIC ; projection vers un écran, une action ou un
traitement avec un type d'implémentation pris dans la liste fermée ; règles
métier sous « Règles : », jamais en ligne ; niveau macroscopique sur les
modules complexes ; listes en ordre constant ; sources citées par nom
complet ; élément issu du seul Canvas signalé pour retrait ou proposition ;
écarts marqués avec leur source.

- **Découpage :** une US par FNC par défaut ; plusieurs si la FNC combine
  des actions distinctes ou des profils et objectifs différents dans les
  sources (INVEST). Aucune US sans FNC source, aucune création de
  fonctionnalité.
- **Informations complémentaires :** tirées de la section 3 de la conception
  fonctionnelle si elle existe, sinon des sources citées ; rien sans source.
- **Estimation :** story points proposés au niveau EPIC seulement, Fibonacci
  modifiée 1, 2, 3, 5, 8, 13, 20, élément de référence à 1 point demandé à
  la première proposition, justification par EPIC. Totaux sur les valeurs de
  l'utilisateur (échelle numérique seulement), charge seulement avec ses
  coefficients ; hors enveloppe, propositions d'arbitrage argumentées.
- **Propositions :** objectif sans source, story points et justifications
  marqués ; ajout d'une ligne `product-backlog` au tableau de l'orientation
  commune.

## Reprise du fichier amorcé et synchronisation

- La reprise se fait après accord ; le préambule note « Géré par
  `product-backlog` depuis le <date> ».
- Valeurs : une FNC découpée garde ses valeurs sur sa première US, lignes
  signalées ; quand une ligne ne peut pas porter les valeurs (orientation
  EPIC, passage en « MVP seul »), elles vont dans « Valeurs à reporter »,
  retirées seulement sur indication de l'utilisateur. Aucune valeur perdue.
- Cartouche conservé, converti au format 0.10.0 à la mise à jour suivante,
  sans nouvelle version.
- Après la reprise, `functional-design` (0.13) écrit seulement 2.1 et son
  historique, ne touche plus au backlog et propose de lancer
  `product-backlog`. Celui-ci se resynchronise à chaque exécution depuis 2.1
  et les lignes d'historique postérieures à son repère ; il possède le
  périmètre MVP / Hors MVP.

## Restitution (`document-product-backlog`)

- Le Markdown fait foi ; vues activables : **détaillée**, **par EPIC**
  (tableau d'estimation, éléments en puces, légende), **version client**
  (colonnes choisies, « Public cible », sans ID, source interne ni
  proposition non validée ; lignes écartées listées dans le message de
  livraison ; totaux en bas).
- Tableurs : onglet « Cartouche » en premier, un onglet par vue, ligne 1
  figée et filtrable, retour à la ligne, puces conservées, totaux par
  formule, couleur d'écart avec légende, aucune cellule fusionnée, nom
  `<Titre> – <Sous-titre> – v<M.m>`. Un Google Sheet est mis à jour sur
  place.
- Word et Google Docs : couverture, page « Sources et versions », vues en
  tableaux. Tableau de différences en section ou onglet.
- Avant de régénérer un tableur, si des valeurs y ont été saisies, renvoi
  vers `product-backlog` pour la reprise ; aucune modification de contenu.

## Fichiers

- `skills/product-backlog/` : `SKILL.md`, `references/backlog-structure.md`,
  `backlog-method.md`, `quality-checklist.md`, `product-backlog-example.md`
  (fictif). Script `skills/project-design/scripts/backlog_check.py` (modes
  `markdown`, `xlsx`, `docx`), à côté des autres scripts pour partager leurs
  tests de mode isolé et de garde mémoire (choix du constructeur).
- `skills/document-product-backlog/` : `SKILL.md`,
  `references/document-structure.md`, `format-guidance.md`,
  `quality-checklist.md`.
- `functional-design` 0.13, orientation commune 0.2, règles qualité
  (chemins `documents/product-backlog.xlsx`). Descriptions des deux skills
  réécrites (exception accordée par la validation du plan).
- Tests : deux tests de contrat, tests du script, listes de placeholders
  mises à jour ; données de démonstration construites dans les tests et,
  pour le rejeu, sous `.local/` (pas de fixture permanente, choix du
  constructeur),
  recettes manuelles `product-backlog.md` et `document-product-backlog.md`.
- Livraison : READMEs, guide utilisateur, vue d'architecture, liste des
  skills de `project-design`, changelog, contexte, manifestes Claude et
  Codex en 0.12.0.

## Vérification

Scénario fictif du § 8 de la demande, joué en Markdown, Excel, Word et une
feuille Google Sheets de test supprimée ensuite : aucune cellule fusionnée,
aucune valeur utilisateur écrasée, aucune source inventée, totaux justes,
version client sans ID ni source interne, cartouche identique partout,
tableau V1.0/V2.0 avec rouge limité aux passages modifiés, aucune version
sans décision.

## Points ouverts

- **Question 7 de création (écarts avec l'expression de besoin
  initiale).** Pour marquer « absent du besoin initial » ou « enrichi », le
  skill doit savoir quel document est ce besoin initial. Proposition : le
  demander à la création (par défaut, le document du client qui exprime le
  besoin, par exemple le cahier des charges ; jamais le Canvas), avec le code de marquage au rendu (par
  défaut astérisque rouge pour « Nouveau », texte bleu pour « Enrichi »,
  comme le projet de référence). Réponse « pas de marquage » : pas de
  colonne `Écart`.

## Laissé au constructeur

Rédaction exacte des références et de l'exemple fictif, format interne du
repère de synchronisation, structure du script de vérification et de ses
tests.

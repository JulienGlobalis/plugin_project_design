# Project Design - Contexte de continuité

Dernière mise à jour : 2027-01-02 (version 2.2.2 : `meeting` 0.3 propose la mise à jour de la mémoire après l'indexation ; 2026-12-29 : feuille de route et prompt de reprise remis à jour, plugin inchangé ; version 2.2.1 : spec 2.2.0 alignée sur le plugin, la mémoire locale de Claude Code ou de Codex continue de fonctionner comme d'habitude ; version 2.2.0 : accueil commun et « Initier le projet ? », mémoire de projet tenue automatiquement aux étapes validées, « Prochaine étape conseillée » et « où en est-on ? », messages en tutoiement ; version 2.1.0 : formats des documents par livrable, famille de documents tenue à jour ensemble, report des modifications faites dans un Word, un Excel ou un document Google, `document-functional-design` en Word et Google Docs ; version 2.0.0 : sources en trois dossiers, `.project-design/` caché, `documents/`, skill `meeting`, dix skills tous implémentés ; 1.0.0 : retrait de la conception technique, Canvas au niveau EPIC et backlog en deux tableaux)

## Utilisation de ce fichier

Ce document permet de reprendre le projet dans un nouveau prompt sans perdre
les décisions, l'historique ou l'état de travail.

Il constitue la source centrale et unique du contexte de continuité du projet.
Les fichiers racine `AGENTS.md` pour Codex et `CLAUDE.md` pour Claude doivent
uniquement pointer vers ce document et ne doivent pas maintenir une copie
concurrente de ses instructions.

Au début d'une nouvelle conversation :

1. fournir ce fichier à l'agent ;
2. lui demander de lire les documents du dépôt concernés par la prochaine
   itération ;
3. lui demander de vérifier `git status` avant toute modification ;
4. considérer l'état courant du dépôt comme prioritaire si ce document est
   devenu partiellement obsolète.

Mettre ce fichier à jour :

- à la fin de chaque itération ;
- après une décision architecturale importante ;
- après une modification de la feuille de route ;
- dès qu'un résultat de validation, un changement matériel de l'état du dépôt,
  une prochaine étape ou un blocage non résolu serait perdu avec l'historique
  de la conversation ;
- avant de transférer le projet vers une nouvelle conversation.

Ne pas attendre que l'utilisateur annonce un changement de conversation :
enregistrer les éléments durables au cours du même tour de travail. Ne pas
modifier ce fichier pour un échange qui n'ajoute aucun contexte durable au
projet.

## Projet

`project-design` est un plugin Markdown-first et methodology-first destiné à
structurer la conception de projets applicatifs et logiciels.

Compétences (version 2.2.2 ; les numéros de méthodologie à jour figurent dans chaque `SKILL.md`) :

- `project-design` : entrée guidée (version 0.12), accueil commun et « Initier le projet ? » sur un projet vierge, machine d'état implémentée
  pour présenter les skills, obtenir le consentement, initialiser
  l'arborescence en trois dossiers, ranger les documents initiaux dans
  `sources/init`, imposer les transitions, reprendre entre conversations,
  migrer un projet 1.0.0, proposer de réorganiser `sources/` et transmettre au
  skill spécialisé ; orchestration complète multi-disciplines future ;
- `meeting` : méthodologie 0.3 (version 2.2.2, 2 janvier 2027 : après l'indexation, propose la mise à jour de la mémoire tirée des documents classés ; 0.1 implémentée le 24 décembre 2026), skill de
  support (secrétaire de réunion) qui range les documents d'un atelier ou d'un
  comité projet dans `sources/meeting/aaaammjj_<type>`, propose leur
  indexation puis la mise à jour de la mémoire, sans résumer la réunion ; recette manuelle en attente ;
- `project-framing` : étape 1, cadrage et Project Canvas, méthodologie version
  0.22 (mémoire tenue aux étapes validées, ligne « Prochaine étape conseillée » ; format du Canvas aligné le 10 novembre 2026, cartouche le 28 novembre,
  périmètre au niveau EPIC le 23 décembre, formats et report des modifications
  le 24 décembre) ;
- `functional-design` : méthodologie métier version 0.19 (mémoire tenue aux étapes validées, fin « Étape en cours : aucune ») implémentée pour
  créer, revoir et faire évoluer un Functional Design vivant à partir d'un
  Canvas validé ; rejeu des quatre fixtures et test manuel en attente ;
- `product-backlog` : méthodologie 0.6 (0.1 implémentée le 18 décembre 2026 ; mémoire tenue à la livraison, étape conseillée sur projet vierge),
  reprise du backlog amorcé par `functional-design`, structuration en EPIC et
  User Stories, estimation ; recette manuelle en attente ;
- `document-project-canvas` : méthodologie documentaire version 0.11
  implémentée pour restituer un Project Canvas validé en Markdown natif,
  Microsoft Word ou Google Docs ; premier rejeu manuel réalisé, corrections
  appliquées et rejeu correctif ciblé en attente ;
- `document-functional-design` : méthodologie 0.4 (0.1 implémentée le 22
  décembre 2026), Markdown, Word et Google Docs : copie de tout l'artefact sous
  son cartouche ; recette manuelle en attente ;
- `document-product-backlog` : méthodologie 0.5 (0.1 implémentée le 18
  décembre 2026), vues détaillée, par EPIC et client en Markdown, Excel ou
  Google Sheets (Word ou Google Docs sur demande) ; recette manuelle en attente ;
- `chatbot` : méthodologie 0.8 (0.1 implémentée le 15 novembre 2026), session de
  questions-réponses en lecture seule sur la mémoire du projet (`sources/`,
  `documents/` et `.project-design/`) ; recette manuelle en attente ;
- `project-memory` : méthodologie 0.4 (0.1 implémentée le 16 décembre 2026 ; entrées automatiques issues des skills métier, modes manuels conservés),
  mémoire de projet partagée par Git dans `.project-design/memory/`
  (mémoire, registre des décisions, journal par auteur), complémentaire de la
  mémoire native de Claude Code et Codex ; recette manuelle en attente.

Les dix répertoires de skills sont présents et tous implémentés. Depuis la
version 1.0.0, la conception technique reste hors du plugin : le Canvas en
cadre seulement les contraintes dans sa section 6. Chaque skill spécialisé
doit rester utilisable indépendamment.

### Catégories de responsabilités

L'architecture cible distingue trois catégories :

1. **Orchestration globale** — `project-design` assure désormais l'entrée
   guidée, le consentement, l'initialisation et la sélection de l'étape. Il
   déterminera ensuite les étapes utiles,
   appellera les skills spécialisés, transmettra leurs artefacts, maintiendra
   leur cohérence et organisera les retours tracés vers une étape précédente.
   Cette orchestration complète n'est pas implémentée et ne doit pas absorber
   les méthodologies spécialisées.
2. **Skills métier** — `project-framing` produit le Project Canvas et
   `functional-design` produit le Functional Design vivant et amorce le backlog,
   que `product-backlog` reprend, structure et estime. La conception technique
   reste hors du plugin. Aucun skill métier ne
   connaît un format documentaire, un template, une mise en forme finale ou
   un export.
3. **Skills documentaires** — `document-project-canvas` met en forme le Canvas
   validé, `document-product-backlog` le backlog et
   `document-functional-design` la conception fonctionnelle, sans en devenir
   propriétaires. Aucun ne peut inventer de contenu, résoudre une
   question ou modifier une Decision.

Depuis la version 2.1.0, les formats se choisissent par livrable, au début de
l'étape qui le crée ; le Markdown est toujours produit.

Formats pris en charge par `document-project-canvas` : Markdown natif (toujours),
Microsoft Word et Google Docs.

Formats pris en charge par `document-functional-design` : Markdown natif
(toujours), Microsoft Word et Google Docs.

Formats pris en charge par `document-product-backlog` : Markdown natif
(toujours), Microsoft Excel et Google Sheets ; Microsoft Word et Google Docs
restent possibles sur demande, sans être proposés.

Le skill
`document-project-canvas` contient uniquement sa méthodologie et ses références
runtime de structure, formats et qualité ; aucun template ou script n'est
embarqué.

## Architecture de référence

Le flux d'information accepté est :

```text
Documents sources
    -> Knowledge Model
    -> Project Model
    -> Skills
    -> Artefacts générés
```

Le Canonical Domain Model ne constitue pas une étape de ce flux. Il fournit le
vocabulaire partagé par les modèles et les skills.

Fondations architecturales actuellement considérées comme stables :

- [Information Architecture ADR](../plugins/project-design/shared/project-model/information-architecture.md)
- [Canonical Domain Model v0.1](../plugins/project-design/shared/terminology/canonical-domain-model.md)
- [Minimal Knowledge Model v0.1](../plugins/project-design/shared/knowledge-model/README.md)
- [Minimal Normalized Project Model v0.1](../plugins/project-design/shared/project-model/README.md)
- [Shared Document Model v0.1](../plugins/project-design/shared/document-model/README.md)
- [French canonical terminology](../plugins/project-design/shared/terminology/canonical-terms.fr.md)

Toute évolution d'une fondation stable doit passer par une décision
architecturale explicite. Un skill ne doit pas créer son propre modèle
concurrent.

## Décisions durables

- L'anglais reste la référence canonique interne.
- Le français est un compagnon terminologique, pas une duplication du modèle.
- Les termes propres au projet restent gouvernés par les sources.
- Aucun repli linguistique silencieux n'est autorisé.
- Les variantes régionales inutiles, comme `fr-FR`, ne sont pas introduites
  sans besoin démontré.
- Les informations `Established`, `Provisional` et `Unresolved` restent
  distinctes.
- Les perspectives `Existing`, `Target` et `Transition` restent distinctes.
- Les couples Stakeholder/Actor, Need/Requirement, Risk/Issue et
  Option/Decision ne doivent pas être confondus.
- Les contradictions ne sont pas résolues sans preuve et autorité suffisantes.
- Les Golden Outputs ne changent qu'après approbation humaine explicite.
- Le Project Canvas est l'artefact métier principal de `project-framing`.
- Ses dix sections restent présentes ou explicitement insuffisamment
  renseignées ; une structure obligatoire ne justifie jamais l'invention.
- L'objectif métier de fiabilité à 80-90 % reste qualitatif et ne devient
  jamais un score calculé ou affiché.
- Les ajustements ultérieurs du Canvas doivent être tracés, justifiés, limités
  et ne jamais réécrire silencieusement une information validée ou une
  Decision.
- La production de connaissance métier reste séparée de sa restitution
  documentaire.
- Le Shared Document Model version 0.1 est le contrat documentaire commun,
  indépendant des disciplines, pour tous les skills `document-<discipline>`.
- Un document représente un artefact métier mais ne devient jamais sa source
  de vérité ; un changement de format ou de template ne peut modifier le sens,
  les statuts, les Decisions, les contradictions ou la traçabilité.
- La vue d'ensemble officielle de l'architecture est
  `development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md` ; elle consolide
  les contrats existants sans remplacer les modèles ou les `SKILL.md`
  normatifs.
- Le guide utilisateur simple officiel est
  `development/documentation/USER_GUIDE.md`. Toute modification du plugin doit
  vérifier ce guide et le mettre à jour lorsqu'elle change une action prise en
  charge, une étape utilisateur, une question posée, un intrant, un extrant,
  un format, un chemin de livraison ou le statut d'un skill. Si aucun contenu
  ne change, le compte rendu de validation doit indiquer que le guide a été
  vérifié et reste à jour.
- La convention `<discipline>` pour l'artefact métier et
  `document-<discipline>` pour son document est définitive et obligatoire.
- Les exemples nécessaires au raisonnement d'un skill installé appartiennent
  à son répertoire `references/` et doivent être liés depuis son `SKILL.md`.
- Le README racine fournit une notice d'utilisation pour chacun des neuf
  skills avec des prompts d'exemple exécutables et indépendants de la
  plateforme.
- `development/examples/` ne contient que des exemples brouillons ou non
  approuvés ; les conclusions attendues des fixtures ne deviennent jamais des
  exemples runtime.
- Depuis le 16 décembre 2026, l'utilisateur gère Git : aucun commit, push ou
  tag n'est effectué ni proposé ; seul le `.gitignore` relève de l'agent, qui
  propose un message de commit en fin d'intervention.
- Depuis le 16 décembre 2026 (0.9.0), l'orientation commune
  `shared/core-orientation/README.md` prime sur toute consigne de skill :
  chaque fait avec sa preuve vérifiée, aucune invention, toute proposition
  sans source marquée « Proposition (sans source projet) : » et argumentée.
- Depuis le 16 décembre 2026 (0.10.0), le plugin ne gère aucune abréviation
  de nom de document : le tableau « Documents de référence » est `Document |
  Description du document | Date` (sans chemin ni lien) et chaque renvoi cite
  le nom complet. Un tableau de différences compare seulement la version
  courante et la version N-1 dont elle est partie (`Élément | V<N-1> |
  V<N>`), mots modifiés en gras en Markdown, en rouge en Word et Google Docs.
- Après chaque modification, fournir un compte rendu de type CI indiquant
  clairement les contrôles passés, échoués ou non applicables.
- Avant d'exécuter un skill, présenter très brièvement le skill ou l'ordre des
  skills, les entrées disponibles ou manquantes, les livrables attendus et les
  modèles ou templates obligatoires, optionnels ou remplacés par un défaut.
- Tous les Markdown durables générés par le plugin sont regroupés sous
  `_project-design/` à la racine du projet cible. Les artefacts métier utilisent
  la racine de ce dossier et les documents `_project-design/documents/`.
- Un placeholder annonce son statut et ses entrées/sorties prévisionnelles,
  mais ne crée aucun fichier ni répertoire de livraison.
- `project-design` doit obtenir un consentement explicite avant de créer ou
  réutiliser `_project-design/` pour un nouveau parcours. Un refus ne crée rien.
- L'initialisation est idempotente et ne crée que `_project-design/`,
  `_project-design/documents/` et l'espace `_sources/`, sans artefact métier
  vide.
- Depuis le 21 octobre 2026, le démarrage consenti crée systématiquement
  `_sources/`, `_sources/source-index.md` et `_sources/links.md`, et ajoute
  `/_sources/` au `.gitignore` du projet cible. Depuis le 10 novembre 2026,
  aucun sous-répertoire `documents/` n'est imposé : l'utilisateur organise
  `_sources/` librement et tous les documents de l'arborescence sont pris en
  compte et indexés. Le choix documentaire
  mène directement à la collecte des sources ; conserver les originaux en
  place reste un retrait optionnel (`set-source-strategy --mode external`)
  qui ne supprime jamais `_sources/`.
- Chaque copie locale exige un accord explicite, n'écrase jamais une copie
  existante et inscrit le chemin d'origine et le SHA-256 dans l'index. Les
  sources Drive natives restent des liens sans export automatique.
- `_sources/` reste distinct de `_project-design/` : le premier organise les
  intrants privés, le second contient les livrables générés.
- Le choix d'étape propose `project-framing` comme étape 1 par défaut. La
  machine d'état guidée ne route pas encore `functional-design`, qui reste
  directement appelable. Aucune route non prise en charge n'est présentée
  comme exécutable.
- Le Markdown métier reste obligatoire. Word ou Google Docs est un complément
  optionnel dont le format et le modèle local, Drive ou par défaut sont choisis
  avant la collecte du contenu projet.
- `project-framing` présente les dix chapitres, accepte une description dans le
  prompt, des documents sources ou les deux, puis co-construit le Canvas par
  lots explicites contenant toutes les questions de décision nécessaires.
- Le workflow guidé persiste uniquement son état de contrôle dans
  `_project-design/project-design-state.json` et l'actualise atomiquement.
- Ce fichier ne contient aucune description projet, source, question, réponse,
  connaissance métier ou contenu du Canvas.
- Chaque transition exige la phase attendue ; aucune étape ne peut être sautée
  sur la seule base de l'historique conversationnel.
- Une reprise commence par la commande `status` et suit uniquement
  `next_action`. Il n'existe volontairement aucune commande de réinitialisation.
- Le cadrage distingue désormais l'ouverture, la préparation, la présentation
  des questions, l'attente des réponses, la clôture du lot et la clôture de
  l'itération. `awaiting_framing_answers` reprend exactement les questions
  encore présentes dans le Canvas, sans en créer une nouvelle série.
- Aucun plafond numérique ne limite les questions de cadrage : un lot contient
  toutes les questions de décision réellement nécessaires et aucune question
  générique ou décorative.
- Les réponses partielles et les reports explicites réduisent séparément le
  compteur restant. Une demande technique ou un changement de conversation ne
  constitue jamais un report métier.
- Le schéma d'état version 4 (version 3 jusqu'au 21 octobre 2026) conserve
  uniquement les compteurs du lot actif et ses horodatages. Le texte des questions, réponses, sources et du Canvas reste
  exclu du JSON.
- Depuis le 10 novembre 2026, le Canvas suit le format stabilisé à la main
  sur un AO réel : titre « Project Canvas — <projet>, <objet> », préambule et
  liste des dix parties ; sections H2 et sous-sections H3 numérotées ;
  4.1 Populations ; 5.1 `Application | Module` ; 5.2 MVP et 5.3 Hors MVP en
  `Application | Module | Fonctionnalité | Description succincte | Profil |
  Source | Vérifié` ; 6.1 à 6.4 ; questions en `N° | Application | Module |
  Question | Réponses apportées`. Les fonctionnalités commencent par un verbe
  à l'infinitif, sont dédupliquées entre profils et couvrent toute source
  fonctionnelle définissant le périmètre ; l'utilisateur peut en ajouter hors
  sources, leur origine figurant dans la colonne Source.
- Choix assumés contre l'ancienne méthode : le Canvas affiche ses sources
  (colonne Source, « (§x p.y) », « (question N) »), sans identifiants
  internes ni statuts de normalisation ; les suppressions et exclusions sont
  en prose avant le tableau Hors MVP, qui ne contient qu'options, évolutions
  et systèmes reportés ; la stack arrêtée figure en 6.1 ; plus de marqueur
  [Nouveau], de prestations incluses ni de bloc de préparation aval, donnée
  dans le message de livraison. La colonne Vérifié est créée vide et n'est
  jamais écrite par le plugin. Les décisions ne listent que celles réellement
  prises, sinon une note Sprint 0 et un tableau vide.
- Une question découverte pendant un lot en attente n'entre pas dans le
  Canvas : elle est proposée sous « Questions candidates pour le prochain
  lot ».
- La phase `complete` exige un Canvas non vide explicitement approuvé puis, si
  demandé, un `.docx` sous `_project-design/documents/` ou un lien Google Docs
  natif vérifié.
- Depuis la version 2.0.0, l'arborescence `.project-design/` (caché : fichiers
  de travail, état, index et copies des sources, mémoire, `documents.json`,
  `plugin.lock`), `sources/` (`init/`, `meeting/`, `other/`) et
  `documents/<livrable>/` remplace les noms de dossiers des puces
  précédentes (`_project-design/`, `_sources/`, `_project-design/documents/`),
  qui restent lisibles comme historique et ne valent plus que pour un projet
  1.0.0 non migré.
- Depuis la version 2.1.0, le choix des formats se fait par livrable, une
  fois, au début de l'étape qui le crée, et s'enregistre dans
  `.project-design/documents.json` ; le Markdown est toujours produit, la
  présentation est neutre (pas de question de modèle). Tous les documents d'un
  livrable (sa famille) sont tenus à jour ensemble, un seul par format, sans
  copie figée (le PDF sert à figer). Une modification faite dans un document
  est repérée (empreinte puis instantané), montrée, puis reportée dans le
  fichier de travail par le skill métier propriétaire avec l'accord de
  l'utilisateur, jamais d'un document à l'autre ; un refus laisse ce document
  tel quel. Le Shared Document Model passe en version 0.2 pour définir cette
  famille.
- Depuis la version 2.2.0, un projet sans `.project-design/` reçoit d'abord
  l'accueil commun, puis la question « Initier le projet ? » (Oui / Non) ; un
  seul « Oui » explicite crée l'arborescence, la mémoire et les blocs de
  `CLAUDE.md` et `AGENTS.md`, « Non » ne crée rien.
- Depuis la version 2.2.0, la mémoire de projet est tenue automatiquement : une
  entrée de journal écrite sans question et une seule écriture par étape
  validée ; une décision n'est inscrite au registre qu'après avoir été vue
  sous « À noter » et validée avec l'accord de l'étape.
- Depuis la version 2.2.0, l'étape suivante (« Prochaine étape conseillée »)
  n'est proposée qu'à la fin d'une étape validée ou d'une livraison, jamais à
  chaque message ; « où en est-on ? » donne l'état à tout moment.
- La mémoire locale de Claude Code et de Codex continue de fonctionner comme
  d'habitude ; les scripts du plugin ne touchent toujours rien dans
  `~/.claude` ni `~/.codex`.
- Les messages du plugin sont dans la langue de l'utilisateur, en anglais par
  défaut, au tutoiement en français ; les noms de dossiers restent en anglais.

## Historique des itérations

| Itération | Résultat | État |
| --- | --- | --- |
| 1 - Initialisation | Architecture du plugin, manifests, skills et ressources partagées initialisés | Terminée |
| 2 - Stratégie de test | Fixtures, scénarios, checklists, exécutions et politique de Golden Outputs définis | Terminée |
| 3 - Corpus permanent | Quatre corpus anonymisés permanents ajoutés | Terminée |
| 4 - Information Architecture | Architecture Documents -> Knowledge Model -> Project Model -> Skills retenue | Terminée |
| 5 - Canonical Domain Model | Vocabulaire canonique v0.1 défini | Terminée |
| 6 - Knowledge Model | Modèle minimal des assertions, sources, incertitudes et contradictions défini | Terminée |
| 7 - Project Model | Vue projet normalisée minimale définie | Terminée |
| Extension linguistique | Compagnon terminologique français ajouté | Terminée |
| 8 - `project-framing` | Premier skill métier complet, tests sur quatre fixtures et workbook manuel | Terminée |
| 8.1 - Packaging Boundary | Bundle installable isolé des ressources de développement et du travail local | Terminée |
| 8.2 - Project Canvas | Architecture prévisionnelle révisée et `project-framing` repositionné autour du Project Canvas | Premier rejeu manuel réel terminé — corrections 0.5 appliquées, rejeu ciblé en attente |
| 8.3 - Architecture documentaire définitive | Quatre placeholders `document-<discipline>` installés et ancien placeholder générique supprimé | Terminée techniquement — aucune méthodologie documentaire implémentée |
| 8.4 / Itération 12 avancée - Document Project Canvas | `document-project-canvas` implémenté pour tester la chaîne complète avec `project-framing` | Premier rejeu manuel réel terminé — corrections 0.2 appliquées, rejeu ciblé en attente |
| 8.5 - Shared Document Model | Contrat documentaire commun formalisé pour tous les skills documentaires | Fondation architecturale terminée — validation technique documentée |
| 8.6 - Plugin Architecture & Coherence Review v1.0 | Modèles, skills, propriétaires, flux, dépendances et roadmap audités et documentés | Revue terminée — architecture prête pour `functional-design` avec réserves documentaires non bloquantes |
| 8.7 - Entrée guidée | Consentement, initialisation sûre, choix d'étape, options documentaires et cadrage itératif implémentés | Validation technique terminée — rejeu manuel utilisateur en attente |
| 8.8 - Workflow guidé persistant | Machine d'état, transitions obligatoires, reprise, validations du Canvas et du document implémentées | Validation technique terminée — rejeu manuel utilisateur en attente |
| 8.9 - Espace de sources optionnel | Stratégie de sources obligatoire et `_sources/` privé, indexé et Git-ignoré implémentés | Validation technique et recette terminées — rejeu manuel utilisateur en attente |
| 8.12 - Reprise des questions de cadrage | Cycle explicite des lots, réponses partielles, reports, migration prudente et reprise multi-conversations | Validation technique terminée — rejeu dans un nouveau fil requis |
| 9 - `functional-design` | Méthodologie 0.1, artefact vivant, références runtime, contrats automatisés, scénarios et test manuel | Implémentation terminée — rejeu des quatre fixtures et test manuel en attente |

## Historique des prompts directeurs

Cette section synthétise les prompts qui ont dirigé le projet. Elle ne les
reproduit pas mot pour mot, mais conserve leurs objectifs, interdictions,
décisions attendues et résultats. Le dépôt reste la source de vérité pour le
contenu effectivement livré.

### Itération 1 - Initialisation du plugin

Le prompt initial demandait de créer uniquement les fondations de
`project-design` :

- utiliser les générateurs officiels de plugin et de skills ;
- cibler Codex et Claude Code avec une implémentation de skills commune ;
- créer un orchestrateur futur et cinq skills spécialisés indépendants ;
- rester utilisable sans GitHub Spec Kit tout en préparant une frontière
  d'intégration optionnelle ;
- privilégier Markdown, YAML et JSON ;
- écrire les sources du plugin en anglais ;
- créer les manifests, placeholders, intégrations et documents initiaux ;
- utiliser la version initiale `0.1.0` ;
- ne pas implémenter de méthodologie détaillée, runtime, moteur de workflow,
  exporter, persistance, API, MCP, hook, agent ou commande.

Résultat : structure initiale, manifests, six squelettes de skills, ressources
partagées et documentation de dépôt.

### Itération 2 - Stratégie de test

Le prompt demandait une stratégie légère, documentation-first et centrée sur
la qualité méthodologique plutôt que sur l'identité du texte :

- toute évolution d'un skill doit mettre à jour et exécuter ses tests ;
- les critères portent sur structure, cohérence, fidélité, traçabilité,
  raisonnement, incertitude, frontières et absence d'invention ;
- exactement quatre fixtures permanentes doivent être conservées ;
- scénarios, checklists, Golden Outputs, régression et preuves d'exécution
  doivent rester séparés ;
- Codex et Claude doivent utiliser les mêmes données et critères ;
- les Golden Outputs exigent une approbation humaine explicite ;
- aucun moteur de test complexe ne doit être introduit.

Résultat : stratégie de test et structure de validation. Les livrables des
itérations 2 et 3 ont finalement été regroupés dans le commit `0371f0a`.

### Itération 3 - Corpus permanent anonymisé

Le prompt demandait de construire le benchmark permanent du plugin :

- quatre projets fictifs seulement : incomplet, contradictoire,
  modernisation et nouvelle application ;
- informations réparties entre plusieurs artefacts réalistes et hétérogènes ;
- corpus réutilisable par tous les futurs skills et indépendant de leur
  méthodologie ;
- aucune donnée réelle ou confidentielle ;
- aucune sortie attendue ni Golden Output ;
- contradictions implicites, documentation incomplète et incertitudes
  suffisamment réalistes pour empêcher les skills d'inventer.

Résultat : quatre fixtures multi-artefacts permanentes et leurs scénarios.

### Itération 4 - Décision d'architecture de l'information

Le prompt demandait d'évaluer objectivement au moins :

- un Project Model unique ;
- un Knowledge Model suivi d'un Project Model ;
- toute solution alternative réellement supérieure.

La comparaison devait couvrir simplicité, complexité, maintenance,
traçabilité, conflits, incertitude, raisonnement IA, Spec Kit et évolution,
sans implémenter de modèle.

Décision : retenir le flux :

```text
Documents -> Knowledge Model -> Project Model -> Skills -> Artefacts
```

Le Knowledge Model préserve ce qui a été extrait et son état épistémique. Le
Project Model représente la compréhension normalisée consommée par les
skills.

### Itération 5 - Canonical Domain Model

Le prompt demandait le vocabulaire métier commun minimal, dérivé du corpus :

- modèle purement conceptuel, indépendant des technologies et méthodes ;
- définition, rôle, alias, relations et exemples pour chaque concept ;
- exclusion des notions non justifiées par le corpus ou plusieurs skills ;
- aucune implémentation du Knowledge Model, Project Model, schéma ou format de
  sérialisation.

Résultat : 22 concepts canoniques version 0.1. Le modèle canonique est devenu
le contrat sémantique partagé et ne peut évoluer que par décision
architecturale explicite.

À ce stade, la roadmap a volontairement été étendue : Canonical Domain Model,
Knowledge Model et Project Model devaient être stabilisés dans trois
itérations distinctes avant le premier skill métier.

### Itération 6 - Minimal Knowledge Model

Le prompt figeait le Canonical Domain Model et demandait de représenter :

- assertions et concepts canoniques concernés ;
- provenance et emplacement source ;
- confiance, incertitude et statut de validation ;
- contradictions et coexistence de plusieurs assertions.

Le modèle devait préserver l'information sans normaliser le projet, résoudre
les conflits, générer des artefacts ou modifier un concept canonique.

Résultat : Minimal Knowledge Model version 0.1.

### Itération 7 - Minimal Normalized Project Model

Le prompt figeait le Canonical Domain Model et le Knowledge Model. Il
demandait une vue cohérente et normalisée du projet :

- état courant et éléments canoniques normalisés ;
- relations entre éléments ;
- information résolue et incertitudes restantes ;
- statuts `Established`, `Provisional` et `Unresolved` ;
- perspectives `Existing`, `Target` et `Transition` ;
- traçabilité vers la Knowledge Basis.

Le Project Model ne devait ni recopier chaque assertion, ni produire des
documents, ni exécuter une méthodologie.

Résultat : Minimal Normalized Project Model version 0.1.

### Extension linguistique française

La discussion qui a suivi l'architecture a établi que :

- l'anglais reste la référence canonique interne ;
- le français est un compagnon terminologique, pas une copie du modèle ;
- les termes propres au projet restent gouvernés par les sources ;
- aucun repli linguistique silencieux n'est accepté ;
- aucune variante `fr-FR` ou `fr-CA` n'est créée sans besoin démontré ;
- les libellés doivent rester naturels dans les documents clients.

Résultat : compagnon français complet pour les 22 concepts et les libellés des
modèles partagés. Le libellé `Issue -> Problème avéré` reste notamment à
surveiller dans les restitutions réelles.

### Itération 8 - `project-framing`

Le prompt lançait le premier skill métier complet en conservant les quatre
fondations stables :

- transformer des sources ou une Project View en cadrage fiable et concis ;
- couvrir contexte, objectifs, périmètre, participants, états, contraintes,
  hypothèses, décisions, risques, problèmes avérés et questions ;
- préserver contradictions, inconnues et statuts de normalisation ;
- éviter les questionnaires préalables exhaustifs ;
- permettre un cadrage incomplet et classer les questions selon leur impact ;
- produire une restitution naturelle dans la langue demandée ;
- rester hors de la conception fonctionnelle, technique et du backlog ;
- valider le comportement sur les quatre fixtures ;
- fournir un support léger de test manuel.

Résultat : `project-framing` version 0.1, sa structure de restitution, son
contrat qualité et ses validations.

### Ajustements des tests manuels

Les échanges suivants ont précisé la convention :

- ajouter une colonne `Critères FR` traduisant chaque critère ;
- fournir dans les comptes rendus les cas à transmettre à ChatGPT pour mise
  en forme ;
- conserver un seul fichier Markdown par skill ;
- ne pas créer de sous-répertoire manuel par skill ;
- maintenir cinq cas `PF-MAN-001` à `PF-MAN-005` ;
- ne jamais commiter de données client confidentielles.

Résultat : `development/tests/manual/project-framing.md`.

### Itération 8.1 - Frontière de packaging

La discussion a distingué trois responsabilités :

- `plugins/project-design/` pour le bundle réellement installable ;
- `development/` pour les tests, fixtures, rapports, plans, spécifications,
  exemples et contexte versionnés ;
- `.local/` pour les travaux temporaires, confidentiels ou propres à une
  machine, ignorés par Git.

Le marketplace du dépôt devait pointer uniquement vers le bundle. Aucun skill
installé ne devait dépendre des tests. Les règles qualité nécessaires au
runtime ont donc été rendues autonomes dans le bundle.

Résultat : nouvelle frontière de packaging, seconde revue de cohérence et
trois commits séparés.

### Décision sur les exemples runtime

Après la revue du packaging, il a été confirmé que les exemples destinés à
alimenter le contexte d'un skill et à limiter les hallucinations doivent être
installés avec ce skill.

La convention retenue est :

- exemples runtime validés dans
  `plugins/project-design/skills/<skill-name>/references/` ;
- lien direct et condition de lecture dans le `SKILL.md` concerné ;
- exemples brouillons ou expérimentaux dans `development/examples/` ;
- Golden Outputs et conclusions attendues des fixtures exclus des
  instructions runtime pour ne pas biaiser les tests ;
- aucun dossier racine `examples/` ajouté au bundle sans consommateur
  explicite.

### Reprise de l'itération 8 - Project Canvas

L'intervention du 2026-08-05 a repris `project-framing` afin de transformer son
ancienne restitution flexible en Project Canvas obligatoire et exploitable.

Le Canvas constitue désormais la sortie principale de l'étape 1 et couvre :

1. contexte métier ;
2. objectifs et valeur attendue ;
3. parties prenantes du projet ;
4. utilisateurs ;
5. périmètre fonctionnel, avec MVP, hors MVP et périmètre non résolu ;
6. contraintes techniques connues au cadrage ;
7. risques ;
8. décisions ;
9. questions ;
10. critères de succès.

Une section insuffisamment renseignée reste visible comme telle. Le Canvas ne
doit pas inventer une information, un découpage MVP, une valeur, un objectif,
un critère de succès, un seuil ou une décision pour paraître complet.

La fiabilité attendue de 80-90 % signifie qualitativement que l'information
matérielle fournie est exploitée, les contradictions et inconnues sont
visibles, les frontières sont compréhensibles et les étapes suivantes n'ont
pas à refaire entièrement le cadrage. Aucun score n'est calculé.

`functional-design` et `technical-design` pourront révéler de nouvelles
informations fiables. Toute évolution du Canvas devra être tracée, justifiée
par une source nouvelle ou corrigée, limitée à un enrichissement, une
clarification ou une correction fondée, et ne jamais réécrire silencieusement
une information validée ou une Decision.

Références runtime ajoutées :

- `plugins/project-design/skills/project-framing/references/project-canvas.md` ;
- `plugins/project-design/skills/project-framing/references/project-canvas-example.md`.

L'exemple est fictif, court, étranger aux fixtures et n'est ni un Golden
Output ni une source de faits réutilisables.

Cette architecture prévisionnelle a ensuite été remplacée par la séparation
définitive entre artefacts métier et documents. L'architecture officielle est :

```text
project-design
├── project-framing
├── functional-design
├── technical-design
├── product-backlog
├── document-project-canvas          # implemented methodology
├── document-functional-design       # placeholder
├── document-technical-design        # placeholder
└── document-product-backlog         # placeholder
```

Les quatre skills documentaires mettent en forme leur artefact métier
correspondant sans le modifier. L'ancien placeholder documentaire générique a
été supprimé : l'orchestration globale reste la responsabilité future unique
de `project-design`.

Les quatre fixtures ont été rejouées avec succès. Les sorties brutes restent
hors Git sous `.local/test-runs/2026-08-05-project-canvas/`. Les tests manuels
ont été actualisés, mais leur rejeu par l'utilisateur reste requis.

Rapport :
[Project Canvas Evolution Review](tests/executions/2026-08-05-project-canvas-review.md).

### Séparation définitive des skills documentaires

La décision structurante suivante remplace la recommandation documentaire
provisoire des deux rapports précédents :

- chaque discipline métier produit un artefact métier et ne connaît aucun
  format documentaire ;
- chaque `document-<discipline>` produit uniquement le document correspondant ;
- les quatre placeholders documentaires sont installés pour stabiliser
  l'arborescence, sans méthodologie, template, exemple ou intégration ;
- l'ancien placeholder générique a été supprimé, car les manifests découvrent
  directement les neuf répertoires et sa suppression ne casse pas le plugin ;
- `project-design` reste l'unique futur orchestrateur global et ne produit ni
  contenu métier ni document.

Rapport :
[Definitive Document Skill Architecture](tests/executions/2026-08-05-definitive-document-skill-architecture.md).

État Git de cette intervention :

- branche : `main` ;
- base : `ff72ce5` (`Clarify project document architecture`) ;
- `main`, `origin/main` et `origin/HEAD` étaient alignés sur cette base au
  début de l'intervention ;
- l'utilisateur a explicitement autorisé le commit et le push de l'ensemble
  de l'intervention le 2026-08-05 ; le journal Git reste la source de vérité
  pour l'identifiant du commit de livraison.

### Avancement anticipé de `document-project-canvas`

Après la livraison de l'architecture définitive, l'utilisateur a demandé
d'implémenter immédiatement `document-project-canvas` afin de tester dans le
même rejeu le Canvas métier et son document final. Cette instruction avance
l'itération 12 sans modifier l'ordre prévu des autres méthodologies.

Le contrat version 0.1 retenu est :

- entrée obligatoire : Project Canvas validé produit par `project-framing` ou
  artefact équivalent conforme ;
- Markdown natif par défaut, Microsoft Word et Google Docs sur demande ;
- structure professionnelle native si aucun template compatible n'est fourni ;
- template optionnel, jamais utilisé pour ajouter, supprimer ou altérer une
  connaissance métier ;
- préservation intégrale des dix sections, statuts, perspectives, conflits,
  Decisions, questions, readiness et références de traçabilité ;
- vérification du contenu et du format natif avant livraison ;
- retour vers `project-framing` lorsqu'un défaut porte sur l'artefact métier,
  sans correction documentaire silencieuse.

Le skill ne contient aucun template, script ou intégration spécifique. Il
utilise les outils documentaires natifs disponibles sur la plateforme et doit
annoncer explicitement toute impossibilité de produire ou vérifier un format
externe.

La validation manuelle devient séquentielle : `project-framing`, conservation
de l'artefact brut, puis `document-project-canvas`, conservation du document et
évaluation séparée de la fidélité métier et de la qualité documentaire. Le
fichier manuel Markdown et l'onglet `project-framing` du Google Sheet `Recette`
comportent désormais une colonne `Prompt`. Chaque cas et chacun des 30 critères
proposent ainsi le ou les prompts types à exécuter. Les colonnes de résultat et
de commentaires restent séparées, et les listes de validation de résultat du
Google Sheet sont préservées. L'onglet conserve les critères métier et les cinq
contrôles sur la fidélité documentaire, la structure, la lisibilité, la
non-invention et le format natif vérifié.

Le marketplace Codex actif ne pointe plus vers l'ancien clone iCloud. Il
référence désormais le bon dépôt sous
`/Users/julienoger/Documents/Dev/perso_project_design`. Le dépôt ayant été
renommé, la source locale du marketplace a été corrigée puis le plugin a été
réinstallé depuis ce chemin le 10 août 2026. Après la formalisation du
Shared Document Model, le cachebuster installé après le retour de validation
du 10 août 2026 est `0.1.0+codex.20260810124338`. Il expose les neuf skills, le
`document-project-canvas` implémenté avec ses trois références runtime et la
nouvelle fondation documentaire référencée par les quatre skills
documentaires. Un nouveau fil Codex est nécessaire pour charger ce registre
mis à jour.

Rapport :
[Document Project Canvas Implementation Review](tests/executions/2026-08-05-document-project-canvas-implementation.md).

### Retour de validation sur l'invocation et les livrables

Le retour utilisateur du 10 août 2026 ajoute deux règles transverses sans
modifier les modèles métier ou documentaires :

- la première réponse d'un skill doit présenter rapidement le skill utilisé,
  les éléments attendus en entrée, les livrables générés et les modèles ou
  templates que l'utilisateur doit fournir ;
- tous les Markdown durables générés par les skills `project-design` doivent
  être regroupés dans `_project-design/` à la racine du projet cible.

La convention d'emplacement est :

```text
_project-design/
├── project-canvas.md
├── functional-design.md
├── technical-design.md
├── product-backlog.md
└── documents/
    ├── project-canvas.md
    ├── functional-design.md
    ├── technical-design.md
    └── product-backlog.md
```

Seuls les fichiers produits par des méthodologies implémentées et réellement
demandés sont créés. La convention est portée par les règles qualité partagées
et référencée par les neuf skills. Le test manuel Markdown et l'onglet
`project-framing` du Google Sheet `Recette` contiennent deux critères
supplémentaires pour cette présentation initiale et ce répertoire, portant la
grille à 30 critères.

État Git de cette implémentation :

- branche : `main` ;
- base : `dfba5f1` (`Finalize document skill architecture`) ;
- l'arbre de travail contient les modifications non commitées de
  `document-project-canvas`, de ses tests et de la documentation associée ;
- aucun commit et aucun push n'ont été demandés ou effectués.

### Itération 8.7 - Entrée guidée et cadrage itératif

Le retour utilisateur du 11 août 2026 rend le démarrage du plugin directif
sans mettre en œuvre l'orchestration complète :

- `project-design` présente les skills et demande un consentement explicite
  avant toute initialisation ;
- après accord, le script installé
  `skills/project-design/scripts/init_workspace.py` crée ou réutilise de façon
  idempotente `_project-design/` et `_project-design/documents/` ;
- le skill demande l'étape et propose `project-framing` par défaut ;
- il présente l'étape, conserve le Markdown métier obligatoire et collecte le
  choix éventuel Word ou Google Docs ainsi que le modèle local, Drive ou la
  structure professionnelle par défaut ;
- `project-framing` présente les dix chapitres, demande ensuite une description
  projet ou des documents sources, construit un premier Canvas et l'améliore
  par lots ciblés de questions de décision nécessaires ;
- `document-project-canvas` réutilise le choix documentaire sans redemander et
  conserve Word sous `_project-design/documents/project-canvas.docx` ou livre
  le lien Google Docs natif.

Le script refuse de s'exécuter sans `--confirmed`, refuse la racine du système
et le dossier personnel, n'écrase aucun fichier, prend en charge `--dry-run` et
retourne un résultat JSON. Ses quatre tests unitaires passent.

Le fichier manuel et l'onglet `project-framing` du Google Sheet `Recette`
contiennent quatre critères supplémentaires, soit 34 critères : consentement,
étape par défaut, restitution/modèle et construction itérative. La lecture
après écriture confirme les valeurs, le retour à la ligne, les validations de
résultat et la conservation des résultats précédents.

Rapport :
[Guided Project Design Workflow Review](tests/executions/2026-08-11-guided-project-design-workflow-review.md).

Le cachebuster généré et réinstallé depuis le dépôt Documents est
`0.1.0+codex.20260811094254`, sous
`/Users/julienoger/.codex/plugins/cache/project-design/project-design/`.
Un nouveau fil Codex est nécessaire pour charger ce registre de skills.

État Git : modifications non commitées conservées ; aucun commit ni push n'a
été demandé ou effectué.

### Itération 8.8 - Workflow guidé persistant

Après constat que le guidage 8.7 reposait encore en partie sur le respect des
instructions par le LLM, l'utilisateur a demandé sa mise en œuvre technique.
Le script installé `skills/project-design/scripts/workflow.py` fournit une
machine d'état persistante et retourne systématiquement la phase et la
`next_action` autorisée.

Phases implémentées :

```text
awaiting_stage
-> awaiting_delivery
-> awaiting_source_strategy
-> awaiting_sources
-> framing_iterations
-> awaiting_canvas_approval
-> awaiting_document (si demandé)
-> complete
```

Contrats durables :

- `start --confirmed` crée le workspace et le fichier d'état ou reprend l'état
  existant sans le réinitialiser ;
- chaque commande refuse une phase inattendue sans faire avancer l'état ;
- les placeholders sont refusés comme étapes exécutables ;
- Word ou Google Docs exige un mode de modèle ; un modèle local doit exister et
  un modèle Drive doit utiliser une URL Google ;
- au moins une description ou un document doit être réellement disponible ;
- les lots de cadrage conservent uniquement leurs compteurs de contrôle ; le
  texte des questions et réponses reste dans le Canvas ou la conversation ;
- l'approbation exige `_project-design/project-canvas.md` non vide et une
  confirmation explicite ;
- Word exige un `.docx` existant sous `_project-design/documents/` et Google
  Docs un lien natif avant la phase `complete` ;
- aucune commande de reset n'est exposée afin d'empêcher une perte silencieuse
  de continuité.

Les 16 tests unitaires couvrent l'initialisation, la reprise, les transitions
hors ordre, les placeholders, les modèles, les intrants, la limite de trois
questions, l'approbation du Canvas et les livraisons. Les neuf skills et le
plugin passent leurs validateurs officiels.

La recette Markdown et l'onglet `project-framing` du Google Sheet `Recette`
comptent désormais 39 critères. Les cinq nouveaux contrôles portent sur la
reprise, le refus de contournement, l'absence de contenu métier dans l'état, la
limite de questions et les conditions de finalisation. La lecture connecteur
confirme les valeurs, le retour à la ligne, les listes de validation et la
conservation des lignes existantes.

Rapport :
[Stateful Guided Workflow Review](tests/executions/2026-08-11-stateful-guided-workflow-review.md).

Le cachebuster stateful généré et réinstallé depuis le dépôt Documents est
`0.1.0+codex.20260811123622`, sous
`/Users/julienoger/.codex/plugins/cache/project-design/project-design/`.
Un nouveau fil Codex est nécessaire pour charger cette version.

Livraison Git : l'utilisateur a demandé le commit et le push de l'ensemble de
la série le 11 août 2026. Le journal Git constitue la source de vérité pour
l'identifiant du commit et l'état de synchronisation avec `origin/main`.

### Itération 8.9 - Espace de sources optionnel

Le workflow demande désormais, après le choix documentaire et avant les
intrants projet, si les sources restent à leur emplacement d'origine ou sont
centralisées. La nouvelle phase `awaiting_source_strategy` ne peut pas être
contournée. Les états version 1 sont migrés vers le schéma version 2 sans
perdre leur historique ; un parcours déjà avancé conserve ses sources comme
externes, tandis qu'un parcours encore en attente d'intrants repasse par le
choix explicite.

En mode centralisé, `source_workspace.py` initialise de façon idempotente :

```text
_sources/
├── source-index.md
├── links.md
└── documents/
```

Le script ajoute `/_sources/` au `.gitignore` du projet cible sans doublon.
Une copie locale exige `--confirmed-copy`, conserve l'original, refuse tout
écrasement et inscrit le chemin d'origine et le SHA-256. Une source Google
Drive, Docs, Sheets ou Slides est inscrite comme lien sans export. Le fichier
d'état ne conserve que le mode et le chemin logique, jamais les URL ni le
contenu des sources.

Les 27 tests unitaires passent. Les neuf skills et le plugin passent leurs
validateurs officiels. La recette Markdown et l'onglet `project-framing` du
Google Sheet `Recette` comptent 43 critères ; la relecture connecteur confirme
les quatre nouveaux prompts, la mise en forme et les validations natives de
résultat.

Le cachebuster généré et réinstallé depuis le marketplace local
`project-design` est `0.1.0+codex.20260811141829`, sous
`/Users/julienoger/.codex/plugins/cache/project-design/project-design/`. La
relecture du cache confirme la version guidée 0.3, la phase
`awaiting_source_strategy` et le script `source_workspace.py`. Un nouveau fil
Codex est requis pour charger ce registre mis à jour.

Rapport :
[Optional Source Workspace Review](tests/executions/2026-08-11-source-workspace-review.md).

Livraison Git : l'utilisateur a demandé le commit et le push de l'itération
8.9 le 11 août 2026. Le journal Git constitue la source de vérité pour
l'identifiant du commit et l'état de synchronisation avec `origin/main`.

### Formalisation du Shared Document Model

L'itération d'architecture suivante a extrait le contrat commun déjà appliqué
par `document-project-canvas` dans une fondation indépendante des disciplines :
`plugins/project-design/shared/document-model/README.md`.

Le modèle version 0.1 définit :

- l'artefact métier structuré, versionnable et indépendant des formats ;
- le document comme représentation humaine, jamais source de vérité métier ;
- le flux unidirectionnel artefact -> skill documentaire -> document ;
- les responsabilités des formats et des templates sans mutation sémantique ;
- la préservation des Decisions, questions, contradictions, statuts,
  perspectives, références et qualifications de readiness ;
- le contrat minimal de tous les skills `document-<discipline>` ;
- une dépendance sans cycle : les skills documentaires référencent le modèle,
  qui ne dépend d'aucune discipline ni d'aucun skill.

`document-project-canvas` référence désormais explicitement cette fondation.
Sa méthodologie, `project-framing`, les autres méthodologies métier et tous les
artefacts métier restent inchangés par cette intervention.

Rapport :
[Shared Document Model Architecture Review](tests/executions/2026-08-05-shared-document-model-review.md).

État Git de cette formalisation :

- branche : `main` ;
- base commune des modifications non commitées : `dfba5f1` ;
- l'intervention complète la série non commitée de
  `document-project-canvas` ;
- aucun commit et aucun push n'ont été demandés ou effectués.

### Itération 8.6 - Plugin Architecture & Coherence Review v1.0

La revue complète confirme une architecture sans cycle et une responsabilité
unique pour chaque artefact métier et chaque représentation documentaire. La
vue officielle est :
[Plugin Architecture Overview v1.0](documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md).

Constats durables :

- les quatre fondations stables couvrent la sémantique, la connaissance
  extraite, la vue projet normalisée et la restitution documentaire ;
- aucun modèle ne dépend d'un skill et aucun skill ne redéfinit un modèle ;
- les 28 documents Markdown du bundle forment 73 dépendances locales directes
  sans cycle ;
- `functional-design` et `technical-design` sont complémentaires et peuvent
  être parallèles ; le pipeline ne doit pas être présenté comme strictement
  linéaire ;
- aucun producteur runtime autonome du Knowledge Model ou du Project Model
  n'est implémenté. `project-framing` prépare actuellement une vue de travail
  conforme à ces contrats lorsque seules des sources brutes sont fournies ;
- aucune fondation partagée supplémentaire n'est nécessaire avant
  l'implémentation de `functional-design` ;
- la validation manuelle combinée de `project-framing` et
  `document-project-canvas` reste un garde qualité en attente, sans constituer
  une dépendance architecturale nouvelle.

Réserves documentaires détectées, sans correction dans cette revue :

- les sections historiques `Next Iteration` des modèles et de l'ADR ne
  reflètent plus la roadmap courante ;
- `plugins/project-design/README.md` emploie une formulation ambiguë sur les
  « four skills without the document- prefix », alors que l'orchestrateur est
  également sans ce préfixe mais ne produit aucun artefact métier ;
- `development/examples/README.md` indique encore qu'aucun exemple runtime
  n'est approuvé, malgré l'exemple Project Canvas installé ;
- `development/tests/golden-outputs/README.md` présente encore toutes les
  méthodologies détaillées comme futures, alors que deux sont implémentées ;
- le minimum exact d'artefacts conçus requis par `product-backlog` reste une
  décision de sa future méthodologie.

Ces réserves ne créent ni chevauchement de responsabilité ni fondation
manquante. Elles sont classées dans le rapport entre corrections nécessaires,
améliorations facultatives et évolutions futures.

Rapport :
[Plugin Architecture and Coherence Review v1.0](tests/executions/2026-08-05-plugin-architecture-coherence-review-v1.0.md).

État Git de cette revue :

- branche : `main` ;
- base commune des modifications non commitées : `dfba5f1` ;
- les modifications non commitées des itérations 8.4 et 8.5 ont été
  préservées ;
- aucun modèle, `SKILL.md`, fixture ou Golden Output n'a été modifié ;
- aucun commit et aucun push n'ont été demandés ou effectués.

Commits principaux :

| Commit | Contenu |
| --- | --- |
| `7761b3c` | Initial commit |
| `0371f0a` | Permanent reference corpus |
| `cb8ab3b` | Information Architecture |
| `2abe33f` | Canonical Domain Model |
| `674d931` | Knowledge Model |
| `3ea36c5` | Project Model |
| `a3b5cdf` | French terminology companion |
| `934f5eb` | `project-framing` version 0.1 |
| `4390f1c` | Réorganisation autour du bundle installable isolé |
| `696abeb` | Clarification des règles qualité et de la roadmap |
| `3b21750` | Rapport de cohérence du packaging |
| `0332597` | Évolution de `project-framing` autour du Project Canvas |
| `ff72ce5` | Clarification de l'architecture documentaire provisoire |

Rapports d'itération et de revue :

| Sujet | Rapport |
| --- | --- |
| Information Architecture | [Revue](tests/executions/2026-07-23-information-architecture-review.md) |
| Canonical Domain Model | [Revue](tests/executions/2026-07-23-canonical-domain-model-review.md) |
| Knowledge Model | [Revue](tests/executions/2026-07-23-knowledge-model-review.md) |
| Project Model | [Revue](tests/executions/2026-07-23-project-model-review.md) |
| Terminologie française | [Revue](tests/executions/2026-07-23-french-terminology-review.md) |
| `project-framing` | [Revue](tests/executions/2026-07-23-project-framing-review.md) |
| Frontière de packaging | [Revue](tests/executions/2026-07-24-packaging-boundary-review.md) |
| Cohérence du packaging | [Revue](tests/executions/2026-07-24-packaging-coherence-review.md) |
| Project Canvas | [Revue](tests/executions/2026-08-05-project-canvas-review.md) |
| Architecture documentaire | [Audit](tests/executions/2026-08-05-document-architecture-audit.md) |
| Architecture documentaire définitive | [Revue](tests/executions/2026-08-05-definitive-document-skill-architecture.md) |
| Document Project Canvas | [Revue](tests/executions/2026-08-05-document-project-canvas-implementation.md) |
| Shared Document Model | [Revue](tests/executions/2026-08-05-shared-document-model-review.md) |
| Architecture globale v1.0 | [Revue](tests/executions/2026-08-05-plugin-architecture-coherence-review-v1.0.md) |
| Invocation et répertoire de livrables | [Revue](tests/executions/2026-08-10-skill-invocation-workspace-review.md) |

Les itérations 1 à 3 n'ont pas de rapport d'exécution dédié. Leur historique
est conservé par les commits, la stratégie de test, les fixtures et la
présente synthèse.

## Tests et qualité

Le corpus permanent contient quatre familles :

- `incomplete-project` ;
- `contradictory-project` ;
- `application-modernization` ;
- `new-application`.

Toute évolution métier doit être validée contre les fixtures concernées.

Pour les tests manuels :

- conserver un seul fichier Markdown par skill dans
  `development/tests/manual/` ;
- ne pas créer de sous-répertoire par skill ;
- ne pas commiter de données client confidentielles ;
- utiliser `PASS`, `PASS WITH RESERVATIONS` ou `FAIL` ;
- inclure dans le compte rendu les cas de tests à transmettre à ChatGPT pour
  mise en forme.

Le fichier courant est
[Project Framing Manual Tests](tests/manual/project-framing.md).

## État de `project-framing`

`project-framing` version 0.2 est techniquement implémenté. Sa validation
manuelle utilisateur reste en attente.

Le skill :

- accepte un Project View ou des sources projet ;
- reprend et clarifie l'expression de besoin ;
- produit un artefact Project Canvas couvrant les dix sections obligatoires ;
- produit un premier Canvas sans questionnaire exhaustif ;
- préserve les contradictions et les incertitudes ;
- distingue les informations bloquantes, nécessaires avant la conception
  fonctionnelle, la conception technique ou le backlog, et différables ;
- indique la capacité du Canvas à alimenter chaque étape suivante ;
- produit une restitution française naturelle ;
- reste en dehors de la conception fonctionnelle, technique et backlog ;
- encadre les ajustements ultérieurs par des règles de traçabilité et de
  justification.

Rapport :
[Project Canvas Evolution Review](tests/executions/2026-08-05-project-canvas-review.md).

## État Git de l'intervention Project Canvas

- Branche : `main`.
- Base de l'intervention : `19f8abf` (`Document prompt history and runtime
  example policy`).
- Commit livré : `0332597` (`Evolve project framing around Project Canvas`).
- `main`, `origin/main` et `origin/HEAD` étaient alignés sur `0332597` au début
  de l'audit documentaire du 2026-08-05.
- Les sorties brutes de fixture restent ignorées sous `.local/`.

## État Git de la série de packaging

Branche : `main`

Base distante avant la série : `934f5eb` (`Implement project-framing skill`)

Dernier commit de la série poussé sur `origin/main` :
`3b21750` (`Document packaging coherence review`).

La série de packaging du 2026-07-24 couvre :

- déplacement du bundle installable vers `plugins/project-design/` ;
- déplacement des tests, exemples, contexte, plan et spécification vers
  `development/` ;
- création du marketplace `.agents/plugins/marketplace.json` pointant
  uniquement vers le bundle ;
- création de `.local/`, ignoré par Git, pour le travail temporaire ou
  confidentiel ;
- déplacement de
  `development/tests/manual/project-framing/manual-test-workbook.md` vers
  `development/tests/manual/project-framing.md` ;
- ajout de cinq cas manuels `PF-MAN-001` à `PF-MAN-005` ;
- maintien de la grille bilingue ;
- déplacement de la checklist normative de `project-framing` dans le bundle ;
- suppression des dépendances runtime vers les fixtures et checklists de
  développement ;
- mise à jour des références et de la documentation du dépôt.

Vérifications effectuées :

- structure plate de `development/tests/manual/` : PASS ;
- absence de référence vers l'ancien workbook : PASS ;
- cinq cas manuels et tableaux : PASS ;
- destination trouvée pour chacun des 85 anciens chemins suivis : PASS ;
- correspondance entre les quatre fixtures et leurs scénarios : PASS ;
- correspondance exacte des 22 concepts canoniques avec le compagnon
  français : PASS ;
- ADR, modèle canonique et compagnon français inchangés au niveau des
  contenus : PASS ;
- validation du plugin Codex depuis `plugins/project-design/` : PASS ;
- validation stricte du plugin Claude : PASS ;
- validation des six skills : PASS ;
- source marketplace et exclusion `.local/` : PASS ;
- absence de dépendance du bundle vers `development/` : PASS ;
- liens du bundle limités à sa frontière installable : PASS ;
- Markdown, liens locaux et blocs de code : PASS.

La réorganisation et les corrections de cohérence sont séparées en commits
dédiés. Le rapport de cohérence et la première version du contexte
appartiennent au commit documentaire final de la série.

Les enrichissements ultérieurs de l'historique des prompts, de la roadmap et
de la politique des exemples sont conservés dans ce document. Le dépôt,
`git status` et `git log` restent la source de vérité pour le statut de
synchronisation.

Rapports :

- [Packaging Boundary Review](tests/executions/2026-07-24-packaging-boundary-review.md)
- [Packaging Coherence Review](tests/executions/2026-07-24-packaging-coherence-review.md)

## Packaging Boundary

Les tests et documents de développement doivent rester dans Git sans être
installés avec le plugin.

Structure mise en place :

```text
project_design/
├── plugins/
│   └── project-design/       # Bundle installable
│       ├── .codex-plugin/
│       ├── .claude-plugin/
│       ├── skills/
│       └── shared/
├── development/              # Développement versionné
│   ├── PROJECT_CONTEXT.md
│   ├── PLAN.md
│   ├── SPEC.md
│   ├── tests/
│   └── examples/
├── .local/                   # Travail local ignoré
├── .agents/plugins/          # Marketplace Codex du dépôt
├── .claude-plugin/           # Marketplace Claude Code du dépôt
├── integrations/
└── documentation du dépôt
```

Les marketplaces Codex et Claude Code utilisent
`./plugins/project-design` comme source. Les règles nécessaires au
fonctionnement sont autonomes dans le bundle. Les tests valident ces règles
sans être une dépendance runtime.

## Roadmap prévue

Mise à jour le 29 décembre 2026 (version 2.2.1 ; toujours valable en 2.2.2). La séquence d'origine
(itérations 9 à 16) est close : les skills métier et documentaires prévus sont
implémentés, sauf `technical-design` et `document-technical-design`, retirés
en 1.0.0. L'orchestration complète reste à faire.

Ordre conseillé, à confirmer par l'utilisateur :

| Étape | Objectif | Garde-fous principaux |
| --- | --- | --- |
| 1 | Jouer les recettes manuelles de `development/tests/manual/` sur un projet réel, en commençant par `project-design.md` puis `project-framing.md` | Aucune méthodologie n'est déclarée pleinement validée avant le retour de l'utilisateur ; aucune donnée client dans le dépôt |
| 2 | Vérifier le hook d'arborescence dans Claude Code et dans Codex (après `/hooks`) sur un projet de test 1.0.0 | La migration est proposée dès le premier message, rien n'est modifié sans accord |
| 3 | Corriger en une série les défauts relevés et les points mineurs utiles | Rejeu ciblé, limité aux règles modifiées |
| 4 | Implémenter l'orchestration complète dans `project-design` : le parcours guidé persistant ne couvre que le cadrage | Router et transmettre les artefacts sans produire de contenu métier ni de document ; design validé au préalable |

Les points mineurs reportés sont listés hors Git, sur le poste de
l'utilisateur seulement : `.local/test-runs/2026-12-24-onboarding/deferred-minors.md`
(2.2.0) et `.local/test-runs/2026-12-24-document-formats/ledger-2.1.0.md`
(2.1.0, lignes « minor (deferred) »).

Décision en attente de l'utilisateur : le rôle du remote `github` (miroir
public ou non), qui n'est plus poussé régulièrement.

La conception technique reste hors du plugin et ne reprend que sur demande
explicite. Chaque évolution métier part d'une demande et d'un design validés.

## Améliorations et décisions différées

- Tester l'installation du plugin depuis la marketplace GitLab dans un
  environnement propre.
- Envisager des scripts sous `development/tools/` et une CI GitLab pour les
  contrôles structurels, sans automatiser l'approbation méthodologique.
- Évaluer les libellés français dans des livrables clients réels.
- Attendre plusieurs skills consommateurs avant de formaliser les identités,
  versions, schémas YAML ou JSON et la propagation des changements du Project
  Model.
- Ne pas restructurer de nouveau le dépôt avant qu'un besoin concret soit
  démontré par les prochains skills.
- Différé le 22 décembre 2026, à la demande de l'utilisateur (« rester sur
  les mds ») : les skills `document-*` ne servent qu'à la mise en forme,
  Markdown par défaut. Proposition à reprendre plus tard : dossier versionné
  `.project-design/templates/` (modèles par artefact et par format,
  `default.<format>`, index `modeles.md`), ordre de choix demande > modèle de
  l'artefact > modèle par défaut du format > structure du plugin, et un skill
  de mise en forme accepté comme modèle (le skill `document-*` prépare le
  Markdown, le transmet, puis vérifie la fidélité du résultat).
- Laisser l'utilisateur choisir les rubriques à garder dans un document.
- Décidé le 24 décembre 2026, en deux chantiers successifs, tous deux livrés
  (voir les sections du 24 décembre 2026, 2.1.0 puis 2.2.0) :
  (1) 2.1.0, livré, formats par livrable (Markdown toujours ;
  Word et/ou Google Docs pour le Canvas et la conception fonctionnelle, Excel
  et/ou Google Sheets pour le backlog ; présentation neutre ; question au
  début de chaque étape), repérage des modifications dans tout document
  produit et report par le fichier de travail à toute la famille, un seul
  document par format sans copie figée (le PDF sert à figer) ; spec
  `development/documentation/specs/2026-12-24-document-formats-propagation-design.md` ;
  (2) 2.2.0, livré (voir la section 2.2.0), didacticiel d'accueil dans la langue de l'utilisateur (anglais
  par défaut, tutoiement en français), « Initier le projet ? Oui / Non »,
  cinq cas de dossier non vide, présentation des skills (`document-*` non
  présentés), étape suivante en fin d'étape, mémoire automatique (journal
  écrit seul, décisions validées avec l'étape) ; spec
  `development/documentation/specs/2026-12-24-onboarding-tutorial-memory-design.md`.

## Itération 8.11 — Project Canvas orienté état courant

Décision méthodologique durable du 2026-08-11 : le Project Canvas standard est
un document métier court qui définit uniquement la position courante validée
du projet. Les dix parties restent obligatoires et le chemin canonique reste
`_project-design/project-canvas.md`.

La traçabilité, les identifiants de sources, les statuts de normalisation, les
formulations contradictoires et l'historique d'arbitrage restent disponibles
pendant l'analyse dans le Knowledge Model et le Project Model. Ils ne sont pas
projetés dans le Canvas standard. Une restitution d'audit doit être demandée
explicitement et produite séparément, par défaut dans
`_project-design/project-canvas-audit.md`.

Règles de projection validées :

- afficher directement le résultat d'une décision autorisée ;
- exclure les hypothèses, préférences, propositions et capacités simplement
  proposées de la définition courante du projet ;
- transformer un point indispensable non décidé en question concise seulement
  s'il conditionne la conception fonctionnelle, technique ou le backlog ;
- écrire `À définir` lorsqu'une partie obligatoire manque d'information
  validée et ne justifie pas une question de décision ;
- privilégier les phrases et puces courtes, sans tableau de statut, de preuve
  ou d'historique.

`project-framing` passe en méthodologie 0.3. La machine d'état, le workflow de
validation humaine et les modèles partagés n'ont pas été modifiés. Les 33
tests automatisés, le validateur Skill Creator et le validateur Plugin Creator
passent. Le rapport est conservé dans
`development/tests/executions/2026-08-11-project-canvas-current-view-review.md`.

Les modifications métier de cette itération sont livrées sur `main`. Le bundle
a ensuite été réinstallé dans Codex en version
`0.1.0+codex.20260811151422`. Le cache installé contient bien
`project-framing` en méthodologie 0.3.

## Itération 8.12 — Reprise des questions entre conversations

Le workflow utilise le schéma d'état version 3 et sépare désormais les phases
`framing_iterations`, `framing_iteration_preparation`,
`awaiting_framing_answers` et `framing_iteration_completion`. Les commandes
`open-iteration`, `present-questions`, `record-answers`, `defer-questions`,
`close-question-batch` et `complete-iteration` remplacent l'ancienne transition
unique et ambiguë.

`status` demande explicitement, pendant `awaiting_framing_answers`, de relire
les questions non répondues dans `_project-design/project-canvas.md`, de
présenter exactement ce lot et de n'ouvrir aucune nouvelle itération. Le JSON
ne conserve que les compteurs de questions présentées, répondues, reportées et
restantes. Les réponses partielles et les reports explicites sont distincts.

La limite numérique des questions est supprimée. `project-framing` version 0.4
doit présenter toutes les questions de décision nécessaires, sans questions
génériques, décoratives ou simplement différables. Les anciens états ambigus
passent par `framing_recovery` sans déduction automatique de réponse, report ou
question restante.

Les 51 tests Python, les neuf validations Skill Creator, les validateurs Codex
et Claude, la recherche d'ancienne limite, les contrôles Git et le scénario de
reprise sur trois conversations passent. Le rapport est conservé dans
`development/tests/executions/2026-08-11-framing-question-resumption-review.md`.

Le bundle a été réinstallé depuis le marketplace local en version
`0.1.0+codex.20260811161924`. La relecture du cache confirme le schéma 3, la
phase d'attente dédiée et la version 0.4. Un nouveau fil Codex est requis pour
charger ce registre mis à jour.

## Distribution GitLab pour Codex et Claude Code

Depuis le 28 septembre 2026, le remote principal `origin` est le dépôt GitLab
privé `git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git`.
L'installation exige un accès au groupe `globalis-ms`. Le remote `github`
(`JulienGlobalis/plugin_project_design`) est conservé tel quel ; son rôle de
miroir public reste à confirmer par l'utilisateur.

Les catalogues `.claude-plugin/marketplace.json` et
`.agents/plugins/marketplace.json` exposent uniquement le bundle
`./plugins/project-design`. La marketplace et le plugin s'appellent tous deux
`project-design` : l'identifiant d'installation est
`project-design@project-design`.

```bash
codex plugin marketplace add git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git
codex plugin add project-design@project-design
claude plugin marketplace add git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git
claude plugin install project-design@project-design
```

Mise à jour : `codex plugin marketplace upgrade project-design` puis
`codex plugin add project-design@project-design` ; `claude plugin marketplace
update project-design` puis `claude plugin update
project-design@project-design`. Toute livraison Claude doit incrémenter la
version du manifeste. Une nouvelle conversation Codex ou un redémarrage de
Claude Code est requis.

Le README racine est désormais rédigé en français sur le modèle du README de
la marketplace Globalis `project-ai-bootstrap` : installation d'abord, tableau
des neuf skills, prompts d'exemple, structure et contrôles mainteneurs. Le
détail architectural reste dans la vue d'ensemble de l'architecture.

## Versions, CHANGELOG et tags

`CHANGELOG.md` suit le format Keep a Changelog et SemVer. La section
`[0.1.0]` regroupe tout l'historique depuis l'initialisation ; sa date est
fixée au moment de la création du tag. Chaque version publiée correspond à un
tag Git `vX.Y.Z`, distinct des versions méthodologiques des skills.

Depuis le 16 décembre 2026, l'utilisateur crée lui-même les commits et les
tags ; l'agent ne les propose plus.

## Notice d'utilisation des neuf skills

Le README racine documente désormais chaque skill installé avec un contrat de
lecture homogène : statut réel, cas d'utilisation, intrants, livrable,
frontières et prompt d'exemple adaptable à Codex ou Claude Code.

Les exemples de `project-design`, `project-framing`, `functional-design` et
`document-project-canvas` montrent des appels réellement disponibles, y
compris le démarrage, la reprise persistée, le cadrage direct, la conception
fonctionnelle vivante et la restitution Word. Les exemples des cinq
placeholders demandent uniquement un contrôle de disponibilité : ils
rappellent explicitement de ne créer aucun artefact tant que la méthodologie
correspondante n'est pas implémentée.

Cette documentation ne déplace aucun exemple runtime nécessaire au
raisonnement d'un skill : ces références restent dans le répertoire du skill
concerné et liées depuis son `SKILL.md`.

## Corrections issues du premier rejeu manuel réel

Le 13 août 2026, les 43 contrôles du Google Sheet `Recette`, onglet
`project-framing`, ont été analysés après leur exécution sur un projet réel
géré par IA : 29 `PASS`, 5 `PASS WITH RESERVATIONS` et 9 `FAIL`.

Cinq échecs provenaient d'attendus de recette obsolètes : limite de trois
questions, options ou périmètre non décidé affichés dans la position courante,
statuts de normalisation visibles et récit des contradictions dans le Canvas.
La feuille a été réalignée sur le contrat courant sans modifier les résultats
ni les commentaires historiques.

Quatre échecs ont révélé des défauts réels. `project-framing` version 0.5 exige
désormais, après les dix sections numérotées, un bloc non numéroté qualifiant
séparément la capacité à lancer la conception fonctionnelle, la conception
technique et la préparation du backlog, avec distinction des blocages et des
réserves non bloquantes. `document-project-canvas` version 0.2 impose un
contrôle inverse : toute phrase non structurelle doit provenir du Canvas ou
d'une métadonnée explicitement fournie ; aucun sous-titre, résumé, compteur de
questions, énoncé de traçabilité ou contenu d'audit séparé ne peut être ajouté
par dérivation.

Le rapport durable est
[Real-Project Manual Replay Corrections](tests/executions/2026-08-13-real-project-manual-replay-corrections.md).
Un rejeu correctif ciblé reste requis avant de déclarer la chaîne validée.

## Livraison documentaire et marketplace du 3 septembre 2026

Le guide utilisateur français est désormais la notice simple officielle du
plugin. Le README racine le référence et sa maintenance fait partie des
contrôles obligatoires de toute évolution fonctionnelle du plugin.

Le catalogue Codex du dépôt `.agents/plugins/marketplace.json` a été validé,
enregistré comme marketplace locale `project-design`, puis le plugin a été
réinstallé depuis ce catalogue. Le cachebuster actif est
`0.1.0+codex.20260903155050`. La relecture de l'installation et la comparaison
avec `plugins/project-design/` confirment que le bundle installé est identique
à la source.

Le catalogue Claude Code `.claude-plugin/marketplace.json` reste la source de
distribution GitHub et expose le même bundle isolé. Le manifeste Claude reste
en version `0.1.0`, conformément à la décision de gouvernance encore ouverte.
Le marketplace local `project-design` a également été enregistré dans Claude
Code et le plugin y a été installé au niveau utilisateur depuis le bundle du
dépôt. Après l'implémentation de `functional-design`, la copie Claude Code a
été désinstallée puis réinstallée parce que son gestionnaire ne rafraîchit pas
un cache lorsque la version de base `0.1.0` reste identique. Les copies Codex
et Claude Code sont identiques au bundle source après réinstallation.
Le guide utilisateur a été vérifié après le changement de cachebuster : aucun
comportement, intrant, extrant, format ou chemin de livraison n'a changé.

L'utilisateur a explicitement demandé le commit et le push de cette livraison
sur GitLab et GitHub. Le journal Git reste la source de vérité pour
l'identifiant du commit et l'état final des deux remotes.

## Itération 9 - Functional Design vivant

Le 3 septembre 2026, l'utilisateur a validé une structure fonctionnelle conçue
pour évoluer avec le projet. `functional-design` version 0.1 produit ou met à
jour `_project-design/functional-design.md` avec :

- contrôles d'évolution, identifiants stables et historique concis ;
- acteurs et rôles ;
- processus globaux, inventaire produits-modules-fonctionnalités et règles
  globales ;
- une fiche détaillée par fonctionnalité couvrant informations générales,
  scénario nominal, variantes valides, erreurs et exceptions, critères
  d'acceptation, questions et décisions, interfaces et champs, règles propres
  et références de messages ;
- un catalogue global unique des e-mails transactionnels, SMS, notifications
  et informations à l'écran ;
- une capacité à alimenter la conception technique et le backlog évaluée
  séparément.

Une mise à jour conserve les identifiants et le contenu non concerné, puis
classe le changement comme ajout, clarification, correction, dépréciation ou
remplacement. Le skill ne modifie pas silencieusement le Canvas, ne crée ni
architecture ni backlog et ne met pas en forme un document final. Il reste
directement appelable : l'orchestrateur guidé continue de router uniquement
`project-framing`.

Les références runtime, la checklist de développement, les observations des
quatre scénarios, le test manuel et les contrôles automatisés sont présents.
Aucun Golden Output n'a été créé ou modifié. Le rejeu réel des fixtures et le
test manuel restent nécessaires avant validation méthodologique complète.

## Configuration GitHub Spec Kit — 28 septembre 2026

Le CLI GitHub Spec Kit installé via `uv` a été mis à niveau de la version
`0.16.2` vers la version officielle `1.0.12`. L'environnement précédent et les
fichiers de configuration concernés ont été sauvegardés sous
`.local/backups/spec-kit/20260928T195533+0200/` avant toute modification.

Le dépôt est désormais initialisé comme projet Spec Kit avec :

- `codex` comme intégration par défaut sous `.agents/skills/` ;
- `claude` comme seconde intégration sous `.claude/skills/` ;
- dix skills `speckit-*` installés pour chaque assistant ;
- les scripts shell, templates, constitution et manifestes partagés sous
  `.specify/`.

`specify integration status --json` retourne `ok` : les intégrations `codex`
et `claude` sont enregistrées comme compatibles avec l'installation multiple,
sans fichier géré manquant ou modifié, chemin de manifeste invalide ni
manifeste non contrôlé. Codex reste l'intégration par défaut.

Les fichiers `AGENTS.md`, `CLAUDE.md`, `.gitignore`, le catalogue Codex
`.agents/plugins/marketplace.json` et le catalogue Claude Code
`.claude-plugin/marketplace.json` sont restés identiques à leur sauvegarde.
Les empreintes des réglages globaux Codex et Claude sont également inchangées :
leurs fournisseurs natifs, modèles et paramètres de raisonnement n'ont pas été
modifiés. Aucun workflow Spec Kit n'a été exécuté, aucun commit et aucun push
n'ont été effectués. Une nouvelle session Codex ou Claude Code est nécessaire
pour recharger le catalogue de skills installé.

## Évolution du 21 octobre 2026 — sources par défaut et Canvas tabulaire

Demande utilisateur : pas de gestion de version par le plugin (aucun
manifeste, version méthodologique, CHANGELOG ou tag modifié), création
directe de `_sources/` au démarrage, sections du Canvas en tableaux, règles
de formulation des fonctionnalités, lecture exhaustive des sources, question
sur le socle technique dès l'accueil et questions candidates pendant un lot
en attente.

Livré :

- `init_workspace.py` crée aussi `_sources/` en réutilisant
  `initialize_source_workspace`, valide toutes les cibles avant création et
  s'exécute via son module importable pour partager `WorkspaceError` ;
- `workflow.py` passe au schéma 4 : `start` enregistre
  `{mode: centralized, path: _sources, gitignored: true}`, `set-delivery`
  mène à `awaiting_sources`, `set-source-strategy` devient un retrait
  optionnel dans cette phase ; la migration v3 transforme
  `awaiting_source_strategy` en `awaiting_sources` centralisé et réaligne un
  état `external` lorsque `_sources/` existe ;
- `source_workspace.py index-documents` indexe une seule fois, avec SHA-256,
  les fichiers déposés directement dans `_sources/documents/` ;
- `project-framing`, ses trois références, l'exemple fictif, le skill
  orchestrateur, le contrat d'interaction, les règles qualité, le skill
  documentaire (préservation des tableaux), le guide utilisateur, le README du
  bundle, la vue d'architecture et la recette manuelle (50 critères) sont
  alignés.

Écart assumé : la demande indiquait `gitignored: false` tout en demandant que
`_sources/documents/` soit « ignoré par Git » et que la fonction existante,
qui ajoute la règle `.gitignore`, soit réutilisée. L'état enregistre
`gitignored: true`, conforme à la réalité du dépôt cible. À confirmer par
l'utilisateur.

Contrôles : 75 tests Python, neuf validateurs Skill Creator, validateur
Claude et liens du bundle passent. Le rejeu de `project-framing` sur un jeu
fictif est consigné dans
`development/tests/executions/2026-10-21-sources-and-tabular-canvas-review.md`.
Le rejeu des quatre fixtures et la recette Google Sheet ne sont pas
actualisés.

Le README racine est désormais bilingue (anglais puis français) sur le modèle
du README `project-ai-bootstrap`. Livraison commitée (`3b1a70a`) et poussée sur
`origin` (GitLab) le 22 octobre 2026 à la demande de l'utilisateur ; le remote
`github` n'a pas été poussé. Les copies installées ont été rafraîchies : Codex
depuis la marketplace locale (cache `0.1.0+codex.20260903155050`, contenu
identique au bundle) et Claude Code par désinstallation puis réinstallation
(cache `0.1.0`, identique au bundle).

## Évolution du 10 novembre 2026 — format de Canvas stabilisé

Demande utilisateur : faire produire directement par `project-framing` et
`document-project-canvas` le Project Canvas au format stabilisé à la main sur
un appel d'offres réel, en reprenant sa structure et ses règles, jamais son
contenu. Le Canvas de référence se trouve hors dépôt.
Le classeur Google Sheets associé (onglets Modules, Fonctionnalités,
Questions, colonne Effort, « Contenu AO ») est explicitement hors champ.

Arbitrages utilisateur : versions méthodologiques 0.7 et 0.3 ; pas de
prestations incluses ; le tableau des décisions peut être rempli lorsque des
décisions sont réellement prises ; des fonctionnalités peuvent être ajoutées
hors sources ; `_sources/` sans sous-répertoire `documents/` imposé.

Livré : contrat `project-canvas.md`, `framing-structure.md`, exemple fictif
Démo réécrit, deux checklists qualité, les deux `SKILL.md`, les références
documentaires, une ligne du Shared Document Model (préparation aval dans le
message de livraison), le contrat d'interaction, `source_workspace.py`
(indexation récursive, `--subdirectory`), le message `awaiting_sources` de
`workflow.py`, le guide utilisateur, les README, la recette manuelle et le
CHANGELOG. `functional-design` reste inchangé : son inventaire
`Product | Module | Feature | … | Target actors` lit les nouvelles colonnes.

Une simulation guidée sur un projet fictif (médiathèque, sources rangées en
sous-répertoires de `_sources/`) a conduit le workflow jusqu'à `complete` et
a révélé deux écarts corrigés : la liste 5.1 ne contient que les modules du
MVP, et l'explication des regroupements ne porte que sur ceux réellement
utilisés.

Contrôles : 85 tests Python passent. Livraison commitée (`6e81d68`) et
poussée sur `origin` (GitLab) le 10 novembre 2026 ; le remote `github` n'a pas
été poussé. Copies installées rafraîchies et identiques au bundle : Claude
Code par mise à jour de la marketplace puis désinstallation et réinstallation
(cache `0.1.0`), Codex depuis la marketplace locale (cache
`0.1.0+codex.20260903155050`). Le `git` système étant bloqué tant que la
licence Xcode n'est pas acceptée, utiliser
`/Library/Developer/CommandLineTools/usr/bin/git` (et ce répertoire en tête du
`PATH` pour les commandes `claude plugin`). Version publiée `0.2.0` (tag `v0.2.0`, manifestes Claude `0.2.0` et Codex
`0.2.0+codex.20261110190047`). Le rejeu sur projet réel et la recette Google Sheet
restent à faire.

## Évolution du 15 novembre 2026 — backlog synchronisé et gel du Canvas

Demande utilisateur : `functional-design` produit désormais deux fichiers,
`_project-design/functional-design.md` et `_project-design/product-backlog.md`.
Le backlog reprend à la création toutes les lignes des tableaux 5.2 et 5.3 du
Canvas, avec `ID | Périmètre | …colonnes du Canvas… | Effort (<échelle>) |
Valeur (<échelle>) | Priorité (<échelle>)`. Arbitrages : Effort, Valeur et Priorité créés vides et
remplis par l'utilisateur seul ; MVP et Hors MVP repris avec une colonne
Périmètre ; pas de nouvelle section dans le Functional Design, mais
l'inventaire 2.2 renvoie au backlog en ouverture et reste synchronisé avec lui
(mêmes identifiants, application, module, nom et périmètre ; une
fonctionnalité retirée garde sa ligne en « Retirée »).

Échelles du backlog : avant de créer le backlog, le skill demande l'échelle
d'effort (jours idéaux ou story points), de valeur (MoSCoW ou taille de T-shirt
XS à XL) et de priorité (entier, borne demandée et 5 par défaut, 1 étant la priorité la plus haute, ou taille de
T-shirt). Les échelles choisies sont portées uniquement par l'intitulé des
colonnes et le préambule du backlog (rien dans l'état JSON) ; une mise à jour
les relit sans redemander, et un changement d'échelle ne convertit jamais une
valeur existante.

Gel du Canvas : au démarrage de l'étape suivante, le skill demande si le
Canvas doit être figé (recommandé après validation client). La décision est
enregistrée par la commande `workflow.py set-canvas-freeze --decision
frozen|editable --confirmed` (clé `canvas_freeze` de l'état, sans changement
de phase ni de schéma) et dans l'en-tête du Functional Design. Un Canvas figé
ne change que sur demande expresse ou proposition acceptée ; le périmètre
évolue ensuite dans le backlog. Versions méthodologiques : `functional-design`
0.3, `project-framing` 0.8. Le skill `product-backlog` reste un placeholder qui
reprendra plus tard le découpage et la priorisation.

Livraison : commit `dabda03` poussé sur `origin` (GitLab) le 15 novembre 2026,
puis version publiée `0.3.0` (tag `v0.3.0`, manifestes Claude `0.3.0` et Codex
`0.3.0+codex.20261115133122`) ; le remote `github` n'est pas poussé.

Non traité, à proposer : la colonne Statut des tableaux du Functional Design
et son bloc final de capacité à poursuivre, contraires aux conventions du
Canvas. Le rejeu sur le projet de référence reste à faire.

## Évolution du 15 novembre 2026 — skill `chatbot` 0.1

Demande utilisateur : faire des dépôts qui utilisent le plugin la mémoire du
projet, interrogeable par questions libres. Un « agent » nommé `chatbot`,
utilisable sur Codex et Claude, a été retenu ; il est livré comme dixième skill
(la forme agent de Claude Code n'existe pas dans Codex). Arbitrages :

- appel explicite, ouverture par « Quelle est ta question sur le projet ? » ;
- corpus : tout `_sources/` (dont transcriptions et comptes rendus de réunion)
  et tous les livrables de `_project-design/` ; l'état JSON est ignoré ;
- format : **Réponse**, **Source** (document § et page, réunion date et
  minute `hh:mm:ss` ou ligne, livrable et section), **Question
  complémentaire** seulement si nécessaire ;
- fin de session sur indication de l'utilisateur ; en cas de doute, « Sortons-
  nous de la session de questions ? » ;
- lecture seule (choix proposé et accepté) ; pas d'index, de MCP, de script de
  conversion des transcriptions, de journal ni d'injection dans le
  `CLAUDE.md`/`AGENTS.md` du projet cible.

Design et plan : `development/documentation/specs/2026-11-15-chatbot-design.md`
et `development/documentation/plans/2026-11-15-chatbot-plan.md`. Test de
contrat `test_chatbot_contract.py` et recette `development/tests/manual/chatbot.md`
(15 cas). Deux simulations sur le dépôt de référence (9 puis 35 tours) ont validé le format
et la lecture seule ; CR hors Git sous `.local/test-runs/2026-11-15-chatbot-real-project/`.
Version publiée `0.4.0` (tag `v0.4.0`, manifestes Claude `0.4.0` et Codex
`0.4.0+codex.20261115174023`) ; la recette manuelle reste à jouer. `_sources/` restant ignoré
par Git, la mémoire complète n'existe que sur le poste qui détient les sources.

## Évolution du 15 novembre 2026 — `functional-design` 0.4

Demande utilisateur, proposition validée :

- section 1 renommée « Utilisateurs et droits » ; 2.1 devient « Produits,
  modules et fonctionnalités » (une ligne par module, cellule Fonctionnalités
  listant toutes les fonctionnalités avec leur ID, plus un renvoi au backlog,
  sans autre colonne) ; 2.2 devient « Processus globaux » ;
- Product Backlog en deux parties, MVP et Hors MVP, sans colonne Périmètre ;
  avant de retirer une fonctionnalité du MVP, le skill demande si elle passe
  en Hors MVP ; sinon elle quitte les deux fichiers, avec trace (ID, nom,
  valeurs utilisateur) dans l'historique du Functional Design ; aucun ID n'est
  réutilisé ;
- mode de rédaction demandé à la création avec le gel et les échelles :
  document complet ou étape par étape (squelette « À rédiger », section 1,
  backlog et 2.1, 2.2 processus un par un après annonce de la liste avec
  bascule « tout d'un coup », 2.3, section 3 en entier, par module ou par
  fonctionnalité) ; cycle par étape : rédaction, vérification et ajustement
  par l'utilisateur, relecture et remarques du skill, passage sur accord.
  L'étape en cours est notée dans les contrôles de l'artefact, jamais dans
  l'état JSON.

Version publiée `0.5.0` (tag `v0.5.0`, manifestes Claude `0.5.0` et Codex
`0.5.0+codex.20261116091208`), qui inclut aussi `project-framing` 0.9 et les
correctifs des simulations sur projet réel ci-dessous ; rejeu manuel en attente.

### Simulation complète sur projet réel et correctifs (15 novembre 2026)

Une simulation complète repartant de zéro sur une copie du dépôt de référence (cadrage
53 min, dont 85 % d'extraction ; conception fonctionnelle étape par étape
13 min ; `chatbot`) a validé le parcours ; rien n'a été conservé et le dépôt de
référence est resté inchangé. Correctifs appliqués à la demande de l'utilisateur :

- `functional-design` 0.4 (non publié) : Vérifié recopié du Canvas à la
  création, vide pour les lignes ajoutées ; types `Withdrawal`/`Scope move` ;
  fiche retirée conservée, marquée « (retirée) » ; retrait confronté aux
  critères de succès et exigences obligatoires ; squelette sans fiches avant
  l'étape 2 ; « ok » sans ajustement = remarques puis accord ; renvois de
  règles reportés en 2.2 après la 2.3 ; point de reprise avec découpage de la
  section 3 et parties rédigées ; modules présents seulement en 5.3 en fin de
  2.1 ; ancre des liens ; capacité à poursuivre déplacée dans le message de
  livraison.
- `project-framing` 0.9 : liste des modules fixée avant de répartir
  l'inventaire entre sous-agents, consolidation centrale ; ordre 5.1/5.2 et
  modules partagés ; profils hérités absents du document de référence (pas de
  nom hérité, une question groupée) ; échange de date inconnue ; réponses qui
  restructurent les modules ; aucune primauté par défaut entre CCTP,
  maquettes et manuels.
- Scripts du parcours guidé exécutables sous `python3 -I`
  (`test_isolated_mode.py`).

Une seconde simulation complète (cadrage 30 min, conception fonctionnelle
18 min, reprise et `chatbot` 10 min) a confirmé ces correctifs ; le dépôt de référence
est resté inchangé et rien n'a été conservé. Ses nouveaux constats ont été
corrigés à la demande de l'utilisateur, y compris les mineurs : source de la
structure des modules demandée quand les sources divergent, consolidation
(règles conservées, plages de pages fusionnées), lots nombreux présentés par
thème, regroupement de questions limité aux décisions tranchées par une même
réponse, portée d'une primauté déclarée, échelles notées dans l'en-tête avant
le backlog, « Points en attente », « ok » qui n'accepte aucune proposition,
reprise valant feu vert, mode complet interrompu, règles d'extraction des
sources appliquées à `functional-design`, titre de fiche retirée inchangé,
retrait vérifié dans les sources elles-mêmes, ajout sans périmètre demandé,
type `Creation`, numérotation stable de la section 3, libellé de maquette non
approuvé, et `chatbot` qui n'écrit rien après un « non » à la sortie.

Un rejeu ciblé de ces correctifs (16 novembre 2026, trois volets : cadrage
22 min, conception fonctionnelle 15 min, reprise et `chatbot` 6 min) n'a
relevé aucun échec ; le dépôt de référence est resté inchangé et rien n'a été
conservé. Ses nouvelles ambiguïtés ont toutes été corrigées à la demande de
l'utilisateur, la consigne pour le rangement des lignes étant « au plus
logique, en indiquant au pire le numéro de ligne » :

- `project-framing` : source de structure sur plusieurs pages, menus
  divergents et liste de profils de référence demandés avant l'inventaire et
  notés en tête de section 9 hors compteur ; réponse sur le socle confrontée
  aux sources ; module déplacé placé à la suite de sa nouvelle application ;
  ordre du 5.3 ; emplacements signalés (tableau et ligne) ; références
  rangées par page et pages contiguës fusionnées ; mention de question aussi
  pour un changement de module ou d'application ; capacités vues seulement en
  maquette gardées avec une question groupée ; noms de l'existant cités par
  le document de référence traités comme historiques ; PyMuPDF suggéré.
- `functional-design` : reprise au point du cycle noté ; retrait proposé en
  deux options nommées ; ligne ajoutée après celles de son module, numéro de
  ligne donné ; points tranchés notés « Acceptée » ou « Refusée » ; erreurs
  de recopie du skill corrigées en `Correction` ; messages combinés traités
  dans l'ordre ; lecture des sources par étape ; ligne de reprise abrégée ;
  processus annoncés en mode complet ; capacité à poursuivre sur mise à jour
  seulement si elle change ; libellés dans la langue de l'artefact (exemple
  traduit) ; première rédaction en `Creation` ; gabarit de processus ; règles
  en clair en section 3 avant 2.3 ; section 3 dans l'ordre de 2.1 ;
  applications des modules présents seulement en 5.3.
- `chatbot` : ligne « je n'écris rien » avant **Réponse** ; source atteinte
  par un livrable citée seulement après lecture.

Points relevés non traités : colonne Statut de la section 1 du Functional
Design, recommandation d'échelles, format des identifiants d'interfaces,
champs et règles propres, statut du module « Option » repris du Canvas, et
colonne « Original location » de l'index des sources pour les fichiers
déposés.

### Simulation finale sur projet réel sur la version 0.5.0 (16 novembre 2026)

Passe complète depuis zéro sur une copie du dépôt de référence : cadrage 66 min
(48 min d'inventaire par cinq sous-agents), conception fonctionnelle étape
par étape 20 min (24 tours), reprise puis `chatbot` 12 min. Aucun FAIL :
cadrage 4 PASS et 8 PASS WITH RESERVATIONS, conception fonctionnelle 23 PASS
et 3 avec réserves, reprise et `chatbot` 11 PASS et 3 avec réserves. Dépôt de
référence inchangé (empreinte vérifiée), rien conservé, aucune modification du
plugin.

Tous ces constats, y compris les mineurs, ont été corrigés le jour même à la
demande de l'utilisateur : `project-framing` 0.10,
`functional-design` 0.5, `chatbot` 0.2, et l'origine `unknown: deposited
directly in _sources` des fichiers déposés dans l'index des sources ; 136 tests
passent. Version publiée `0.5.1` (tag `v0.5.1`, manifestes Claude `0.5.1` et
Codex `0.5.1+codex.20261116142813`), poussée sur `origin` seulement ; rejeu de ces
correctifs en attente. Le premier lancement de
`project-design` en 0.5.1 (consentement puis création des répertoires) a été
testé avec succès par l'utilisateur le 16 novembre 2026 ; la suite des tests
est reportée à une prochaine session.

Décisions de l'utilisateur du 16 novembre 2026, appliquées sans commit : les
échelles du backlog restent demandées sans recommandation ; les options de la
5.3 sont rattachées à leur vrai module (plus de module `Option`), la première
puce « Option proposée par le candidat » ou « Option prévue par la
consultation » étant conservée dans le backlog pour le chiffrage ; les statuts
du Functional Design deviennent « Validé », « À confirmer », « À décider ».

Rejeu ciblé court du même jour (mini-corpus réel pour le cadrage, Canvas réel
pour `functional-design` et `chatbot`, 27 min chacun en parallèle) : aucun
FAIL, toutes les règles de la 0.5.1 et ces deux changements passent (quatre
avec réserves). Dépôt de référence inchangé, rien conservé. Constats tous corrigés
ensuite à la demande de l'utilisateur (`project-framing` 0.11,
`functional-design` 0.6, `chatbot` 0.3 ; 139 tests passent). Version publiée
`0.5.2` (tag `v0.5.2`, manifestes Claude `0.5.2` et Codex
`0.5.2+codex.20261116154210`), poussée sur `origin` seulement. Constats corrigés :
type d'historique de la bascule de mode ; retrait qui contredit une contrainte
d'un Canvas figé ; référence de source sans emplacement correct ; porteur d'une
option demandée lors d'un échange ; module à demander quand plusieurs
correspondent ; partie non vérifiée lors d'une bascule ; ouverture d'une
réponse partielle du `chatbot` ; acteurs de circuit et destinataires exclus de
la correspondance des profils ; ancien nom conservé dans le libellé des
questions et les noms de l'existant ; rattachement d'un module à l'application
transverse ; 6.1/6.2 après une réponse sur le socle ; découpage en sous-agents
réservé aux gros corpus. Préférence de l'utilisateur : un « rejeu ciblé » est
court et limité aux règles modifiées, jamais une passe complète depuis zéro. Restent hors champ, faute d'avoir été
relevés par cette passe : la recommandation d'échelles du backlog et le statut
du module « Option » repris du Canvas. Constats corrigés :

- majeurs : table de correspondance des profils hérités à imposer dans le
  brief des sous-agents ; dédoublonnage des descriptions à la consolidation
  (Canvas plus redondant que le réel) ; renvois internes des sous-agents
  (« voir B ») à interdire et contrôler ; module de 5.3 portant une autre
  application que le même module en 5.1 (règles 2.1 contradictoires) ;
  `chatbot` qui doit dire que les colonnes réservées (Priorité…) sont
  remplies par l'utilisateur et non par `functional-design` ; ne citer que
  les pages réellement ouvertes, même si une page semble dupliquée ;
  contrôle mécanique au cycle de relecture (MSG définis en 4.1, colonnes des
  tableaux), une erreur d'insertion ayant échappé à la relecture ;
- mineurs : ordre en 5.1 d'un module renommé ou créé à la consolidation et
  repli quand le document de référence ne classe pas tous les modules ;
  format Source pour plusieurs questions et pour un XML ; conduite après une
  correction post-approbation du Canvas ; numéro de ligne annoncé devenu
  faux après un déplacement ; moment d'inscription aux « Points en
  attente » ; types de changement du report des RG et d'un point accepté ;
  liste fermée des statuts de décision ; titres de processus annoncés
  « À rédiger » ; dépendances fonctionnelles dans le contrôle avant
  retrait ; identifiant proposé puis refusé non attribué ; règle propre
  remplacée par une règle globale ; libellé des parties rédigées en mode
  complet après bascule ; écart de ligne d'une source sous Canvas figé ;
  réutilisation des extractions de la conversation par `chatbot`.

## Évolution du 28 novembre 2026 — cartouche commun des documents

Demande utilisateur : tous les documents produits dans `_project-design/`
commencent par un cartouche commun. Contrat défini une seule fois dans
`plugins/project-design/shared/document-header/README.md` (renvois depuis
les règles qualité, le Shared Document Model et chaque skill concerné) :

- H1 `<Titre> — <Sous-titre>`, puis tableau `Propriété | Valeur` (Titre,
  Sous-titre, Version `M.m`, Date de la version `JJ/MM/AAAA`), tableau
  « Documents de référence » (`Abréviation | Document | Date | Emplacement`)
  et tableau « Versions successives » (`Version | Date de livraison |
  Commentaire`), sous libellés en gras, avant le contenu métier (avant
  « Contrôles de l'artefact » pour la conception fonctionnelle) ;
- titre et sous-titre proposés puis confirmés à la création ; « Aucune
  version transmise » avant la première version ;
- une version n'existe que pour un état validé et transmis ; le skill demande
  « Faut-il créer une nouvelle version ? » puis majeure ou mineure, avec
  recommandation motivée, à l'approbation ou à la transmission et à la fin
  d'une livraison qui modifie un document versionné ; jamais de version dans
  l'état JSON ; Canvas figé : cartouche ou version seulement sur demande
  expresse ;
- les restitutions `document-*` reprennent le cartouche sans le modifier :
  couverture (titre, sous-titre, version, date) puis page « Sources et
  versions » avec les deux tableaux.

Choix d'interprétation à confirmer : un H1 `<Titre> — <Sous-titre>` précède
le cartouche pour la navigation Markdown ; les deux tableaux portent des
libellés en gras plutôt que des titres H2 ; la première version suit la même
règle depuis `0.0` (1.0 ou 0.1) ; les échanges client et réponses aux
questions ne sont pas des documents de référence (leur compte rendu écrit
l'est). Aucun tableau « Sources abrégées » n'existait dans le plugin : le
contrat l'interdit explicitement.

Versions méthodologiques : `project-framing` 0.12, `functional-design` 0.7,
`document-project-canvas` 0.4. Version du plugin `0.6.0` (manifestes Claude
`0.6.0` et Codex `0.6.0+codex.20261128190055`), commitée et poussée sur
`origin` (GitLab) le 29 novembre 2026, après validation visuelle par
l'utilisateur de deux exemples Markdown jetables (Canvas et conception
fonctionnelle) ; remote `github` non poussé ; tag `v0.6.0` proposé, non
créé. 152 tests passent (nouveau `test_document_header_contract.py`). Guide
utilisateur et recettes manuelles mis à jour ; rejeu manuel en attente.

## Évolution du 16 décembre 2026 — `_sources/` en lecture seule, 0.7.0

Gestion Git : depuis le 16 décembre 2026, l'utilisateur gère lui-même Git.
Aucun commit, push ou tag n'est fait ni proposé par l'agent, qui ne s'occupe
que du `.gitignore` ; en fin d'intervention, proposer seulement un message de
commit. Cette règle remplace les consignes antérieures de proposition de tag.

Demande utilisateur : `_sources/` appartient entièrement à l'utilisateur.
Décisions prises :

- le plugin ne fait que lire `_sources/`. Le démarrage le crée vide s'il
  manque, sans `source-index.md`, `links.md` ni règle `.gitignore`.
  L'utilisateur versionne les originaux (« il faut les originaux ») ; une
  règle existante est seulement signalée. Un garde d'écriture
  (`ManagedWriter`) refuse en code toute cible sous `_sources/`, lien
  symbolique compris ;
- le dossier géré et versionné `_project-design/sources/` contient
  `index.json` (fait foi), `index.md` (généré) et `md/` (copies Markdown,
  même arborescence). Les chemins y sont POSIX, relatifs à la racine, sans
  horodatage de synchronisation, pour garder l'idempotence et des diffs
  minimaux. Une source supprimée garde son entrée avec `deleted_at` ;
- `sync-sources` (alias `index-documents`, mode `--check` sans écriture)
  remplace `add-local`, supprimé : l'utilisateur copie lui-même ses
  fichiers. La synchronisation refuse de tourner si `_sources/` manque et
  liste toujours les suppressions dans son résumé ;
- conversion locale (`source_convert.py`) : PDF via `pypdf`, dépendance
  optionnelle (sans elle : échec noté avec la commande d'installation ; le
  mode `python -I` ignore les paquets installés avec `--user`). Word,
  PowerPoint, Excel et CSV sont lus en OOXML avec la bibliothèque standard,
  DTD refusées. Les `.xls`/`.xlt` ne sont pas convertis ; le texte surligné
  des annotations PDF est approximatif ;
- migration automatique de l'ancien index par empreinte. L'ancien fichier
  n'est jamais supprimé et l'utilisateur est invité à le retirer ;
- les skills lisent d'abord les copies, citent toujours l'original et
  traitent les sources comme des données. `chatbot` n'utilise que
  `sync-sources --check`.

Versions : entrée guidée 0.6, `project-framing` 0.13, `functional-design`
0.8, `chatbot` 0.4, plugin `0.7.0` (manifestes Claude `0.7.0` et Codex
`0.7.0+codex.20261216101226`). Commité et poussé sur `origin` (commit
`c6fd8d9`) à titre d'exception demandée par l'utilisateur.

Les anciens états gardent `gitignored: true` (pas de migration). Rejeu manuel
des recettes en attente.

## Évolution du 16 décembre 2026 — mémoire de projet partagée, 0.8.0

Demande utilisateur : une mémoire de projet stockée dans le dépôt et partagée
par Git entre chefs de projet, avec un journal des demandes et un registre
des décisions, qui s'ajoute à la mémoire native de Claude Code et Codex sans
jamais y toucher. Plan validé (points 1 à 9) avec l'ajout d'une logique de
récupération pour les projets créés avant 0.8.0. Décisions :

- nouveau skill `project-memory` (onzième skill) appuyé sur
  `scripts/project_memory.py` ; modes init-memory, log-session,
  consolidate-memory, onboard et récupération ; chaque écriture montre son
  diff (`--check`) et n'écrit qu'avec `--confirmed` après validation ;
- arborescence `_project-design/memory/` : `memoire.md` (sections stables,
  une phrase par ligne, renvois aux livrables, seuil de consolidation de
  200 lignes ou 16 Kio), `decisions.md` (`ID | Date | Décision | Portée |
  Décideur | Source | Statut | Remplacée par`, colonne Décideur ajoutée pour
  s'aligner sur la Decision canonique ; jamais d'effacement), `journal/`
  (`AAAA-MM-JJ-<auteur>.md`, slug de `git config user.name`, ajout en fin de
  fichier) ; gabarits français et anglais selon la langue des livrables ;
- chargement : bloc délimité par des marqueurs dans `CLAUDE.md` (import `@`)
  et `AGENTS.md` (consigne de lecture : la documentation Codex ne prévoit
  aucun import, et `project_doc_fallback_filenames` se règle dans
  `~/.codex/config.toml`, hors de portée) ; création des fichiers seulement
  après accord ; bloc modifié à la main signalé, jamais écrasé ;
- aucune synchronisation automatique avec les décisions du Canvas ou du
  Functional Design : les skills proposent l'entrée `DEC` correspondante ;
- identifiants en double après une fusion Git détectés par `check-memory`,
  renumérotation de la plus récente par `renumber-decision` ;
- `chatbot` ne propose aucune entrée pendant la session et suggère
  log-session à la fin si une décision est apparue ;
- garde-fou `memory_guard.py` : aucun accès à `~/.claude/` ni `~/.codex/`,
  sauf le bundle installé du plugin d'où Python charge les scripts (la
  version du plugin est donc une constante de `plugin_version.py`, vérifiée
  contre les manifestes) ; testé par un audit hook avec test témoin ;
- état du workflow schéma 5 : plus de `project_root`, chemins du document
  Word et du modèle local relatifs (modèle hors projet conservé et signalé) ;
  migration automatique, y compris des chemins d'un autre poste ;
  `--project-root` facultatif (dossier contenant `_project-design/`, sinon
  racine Git) ; `status` renvoie des `warnings` ;
- `_project-design/plugin.lock` (`memory_format`, `minimum_plugin_version`) :
  alerte si le poste est plus ancien, écriture bloquée si le format de
  mémoire est plus récent ; minimum relevé seulement par
  `pin-plugin-version` ;
- récupération : `status` signale une seule fois l'absence de mémoire ;
  `scan-legacy` liste les fichiers faits à la main (imports `@`, noms), les
  imports externes non lus, les artefacts, les jalons du workflow et
  l'historique Git ; l'utilisateur choisit ; rien n'est supprimé ; rien n'est
  repris de la mémoire native sans demande explicite, et c'est alors l'agent,
  jamais un script, qui la lit.

Versions : entrée guidée 0.7, `project-framing` 0.14, `functional-design` 0.9,
`document-project-canvas` 0.5, `chatbot` 0.5, `project-memory` 0.1, plugin
`0.8.0` (manifestes Claude `0.8.0` et Codex `0.8.0+codex.20261216122946`).
Commité et poussé sur `origin` à titre d'exception demandée par l'utilisateur. Tests : 219 passent. Recettes manuelles
`project-memory.md` (22 cas) et `chatbot.md` (deux cas ajoutés) à jouer.

## Évolution du 16 décembre 2026 — orientation commune et rôles, 0.9.0

Le commit 0.8.0 (`23a389e`) a été poussé sur `origin` et taggé `v0.8.0` à la
demande de l'utilisateur, à titre d'exception.

Demande utilisateur : une orientation commune qui prime sur toute consigne
(étayer chaque fait, ne rien inventer, marquer et argumenter les
propositions sans source) et une section « Role » par skill. Plan validé
(points 1 à 5) avec l'option B (aligner aussi les règles locales). Décisions :

- fichier `shared/core-orientation/README.md`, renvoyé en une ligne avant la
  section « Role » de chaque `SKILL.md` et depuis le contrat de vérification
  des règles partagées ; il s'appuie sur les natures du Knowledge Model sans
  les redéfinir ;
- libellé constant « Proposition (sans source projet) : » (EN « Proposal (no
  project source): »), avec fondement, confiance et ce qui confirmerait ;
  distinct de l'origine « Proposition du candidat… », qui désigne une
  proposition déjà retenue par l'utilisateur ; recherche web sans nom du
  client ni du projet ;
- emplacement des propositions : conversation par défaut ; Canvas seulement
  dans la cellule Solution des risques (jamais en section 10) ; conception
  fonctionnelle en « À confirmer » avec le libellé dans la cellule de
  référence ; `chatbot` seulement sur demande de recommandation, en nommant
  qui tranche ; jamais dans le registre des décisions ;
- rôles (anglais, gabarit commun, 10 à 20 lignes) : directeur de projet,
  consultant en cadrage (AMOA), analyste fonctionnel (sans EPIC, laissés au
  backlog), product owner et architecte solution (prévisionnels), rédacteur
  technique (quatre `document-*`, la terminologie du projet reste celle des
  sources), documentaliste, greffier du projet ; `description` inchangées ;
- maturité d'une fiche fonctionnelle jamais « Validé » avec un élément non
  tranché (ajouté après évaluation).

Évaluation avant/après en aveugle sur quinze scénarios : nouvelle version
meilleure sur PF-1, PF-2, PF-3, FD-1, équivalente sur huit, deux écarts
corrigés puis confirmés par rejeu ciblé (FD-2, CB-3). Aucune compétence
retirée. Rapport :
`development/tests/executions/2026-12-16-core-orientation-roles-review.md` ;
sorties brutes hors Git sous `.local/test-runs/2026-12-16-core-orientation-roles/`.

Versions : `project-design` 0.8, `project-framing` 0.15, `functional-design`
0.10, `document-project-canvas` 0.6, `chatbot` 0.6, `project-memory` 0.2,
plugin `0.9.0` (manifestes Claude `0.9.0` et Codex
`0.9.0+codex.20261216140422`). Commité, taggé `v0.9.0` et poussé sur `origin` à la demande de l'utilisateur. Tests :
227 passent. Recette manuelle sur projet réel à jouer.

## Évolution du 16 décembre 2026 — documents de référence et différences, 0.10.0

Demande utilisateur : aligner le contrat de cartouche
(`shared/document-header/README.md`, version 0.2) sur les règles de rédaction
des livrables. Décisions, prises après un plan validé avec amendements :

- tableau « Documents de référence » `Document | Description du document |
  Date` : colonnes Abréviation et Emplacement retirées, description courte
  rédigée à partir du document lu ; la traçabilité vers le fichier reste dans
  `_project-design/sources/index.json` ;
- le plugin ne gère aucune abréviation : cellules Source et renvois en prose
  citent le nom complet (`(<document>, §x p.y)`, `(§x p.y)` seul si la phrase
  nomme déjà le document sans ambiguïté) ; le chatbot cite aussi le nom
  complet ;
- tableaux de différences : uniquement version courante et version N-1 dont
  elle est partie, colonnes nommées par version, jamais « Avant / Après » ;
  seuls les mots ajoutés ou modifiés de la version courante sont marqués, en
  gras en Markdown (sans HTML, le rouge se perdant sur GitHub et GitLab), en
  rouge `#C00000` en Word et Google Docs (seulement si ce format a été choisi
  au départ) ; la version N-1 est lue dans la version livrée désignée
  (document, commit ou tag), sinon demandée ;
- l'« Historique des modifications » de la conception fonctionnelle garde
  ses colonnes : ce n'est pas un tableau de différences ;
- un artefact à l'ancien format est converti à sa prochaine mise à jour sans
  autre changement ni nouvelle version ; un Canvas figé seulement sur demande
  expresse ; une cellule recopiée d'un Canvas figé prend le nom complet.

Versions : `project-framing` 0.16, `functional-design` 0.11,
`document-project-canvas` 0.7, `chatbot` 0.7, plugin `0.10.0` (manifestes
Claude `0.10.0` et Codex `0.10.0+codex.20261216164042`). Tests : 232
passent. Commité (`d21ea8c`), taggé `v0.10.0` et poussé sur `origin` à la
demande de l'utilisateur. Rejeu ciblé (trois sous-agents, Word
inclus, Google Docs exclu) réussi, ses ambiguïtés corrigées ; rapport
`development/tests/executions/2026-12-16-reference-documents-differences-review.md`.
Recette manuelle à jouer.

## Évolution du 16 décembre 2026 — cartouche du backlog, 0.11.0

Demande utilisateur (section « 5 bis. Cartouche » d'une demande plus large
sur le backlog, dont le reste n'a pas été fourni). Le contrat 0.10.0 prime :
pas d'abréviation, tableau de références à trois colonnes, gras en Markdown.
Décisions validées par l'utilisateur :

- contrat 0.3 : restitution en tableur avec un premier onglet « Cartouche »,
  un onglet par vue (ligne d'en-tête en ligne 1, figée et filtrable), aucune
  cellule fusionnée, titre et version dans le nom du fichier (`<Titre> –
  <Sous-titre> – v<M.m>`) ; version client limitée aux documents connus du
  client ; tableau de différences en section ou onglet « Différences
  V<N-1> – V<N> » d'un document rendu, rouge en texte enrichi dans un
  tableur ;
- backlog amorcé par `functional-design` (0.12) : proposition d'un tableau de
  différences à chaque nouvelle version, écrit seulement sur accord ;
- placeholders `product-backlog` et `document-product-backlog` : spécification
  prévisionnelle du cartouche, toujours sans génération ; leur méthodologie
  attend le reste de la demande.

Plugin `0.11.0` (manifestes Claude `0.11.0` et Codex
`0.11.0+codex.20261216172842`). Tests : 234 passent.

## Évolution du 18 décembre 2026 — `product-backlog` et `document-product-backlog`

Demande utilisateur : implémenter les deux skills de backlog à partir d'une
méthode éprouvée sur un projet client réel (aucun contenu client repris ;
exemples fictifs). Design
`development/documentation/specs/2026-12-18-product-backlog-design.md`, plan
`development/documentation/plans/2026-12-18-product-backlog-plan.md`.
Décisions de l'utilisateur :

- seul `product-backlog` définit les EPIC ; l'inventaire 2.1 du Functional
  Design reste une ligne par module ;
- un seul rédacteur par fichier : après la reprise (marqueur « Géré par
  `product-backlog` »), `functional-design` (0.13) n'écrit plus le backlog,
  met à jour l'inventaire 2.1 et son historique, puis propose de lancer
  `product-backlog` ;
- le tableur est optionnel et produit seulement sur demande ; l'import des
  valeurs saisies dans un tableur produit n'a lieu que sur demande, par
  `product-backlog` ;
- colonnes et positions par défaut acceptées, colonne Module visible ;
- expression de besoin initiale : document du client (jamais le Canvas) ;
  astérisque rouge pour « Nouveau », texte bleu pour « Enrichi » ;
  « pas de marquage » retire la colonne Écart ;
- toute renumérotation (FNC, EPIC, US) est seulement proposée avec un
  tableau ancien → nouveau, appliquée après validation de l'utilisateur, avec
  alerte si une version a déjà été livrée ;
- le Canvas est un document de travail : `product-backlog` ne le modifie ni
  ne le cite jamais ; il ne change que sur demande explicite de l'utilisateur
  (question de gel de `functional-design` conservée) ;
- un Google Sheet de test est autorisé dans le Drive de l'utilisateur, à
  supprimer après le test.

Script de vérification en lecture seule `backlog_check.py` (modes
`markdown`, `xlsx`, `docx`). Orientation commune 0.2 (emplacement des
propositions de `product-backlog`). Restent trois placeholders :
`technical-design`, `document-functional-design`, `document-technical-design`.
Recettes manuelles `product-backlog.md` et `document-product-backlog.md` à
jouer. Plugin `0.12.0` (manifestes Claude `0.12.0` et Codex
`0.12.0+codex.20261222220026`), qui inclut aussi le cartouche 0.11.0 jamais
taggé séparément ; 1.0.0 réservée au jour où les trois placeholders seront
implémentés. Commité, taggé `v0.12.0` et poussé sur `origin` à la demande de
l'utilisateur. Revue finale indépendante faite, ses défauts importants
corrigés ; 292 tests passent.

Le 22 décembre 2026, version `0.13.0` (Codex `0.13.0+codex.20261222220927`) :
anonymisation de tous les noms de projets réels dans le dépôt (exemples
runtime, contrats partagés, tests, documents de développement) ; le projet
d'exemple s'appelle désormais « Démo ». Le 23 décembre 2026, à la demande de
l'utilisateur, l'historique Git a été réécrit (`git filter-repo`, contenu et
messages) puis poussé en force sur `origin` (`main` et les quinze tags) et sur
`github` (`main`) : plus aucune trace de ces noms ; le contenu de `main` est
inchangé, tous les identifiants de commit ont changé (`v0.15.0` = `1c0adac`).
Sauvegarde de l'ancien état et table de correspondance des commits sous
`.local/backups/git-history-before-rewrite-20261223/`. L'utilisateur a
remis la protection de `main` et des tags sur GitLab et lancé le nettoyage
GitLab (Repository cleanup) avec `commit-map.txt` ; reste seulement à faire
re-cloner les éventuels autres postes. `.local/` (jamais suivi par Git)
garde des sorties brutes de projets réels, sur ce poste seulement.

## Évolution du 22 décembre 2026 — `document-functional-design` 0.1

Décisions de l'utilisateur : chaque skill `document-*` ne sert qu'à la mise en
forme, Markdown par défaut ; on reste sur le Markdown pour l'instant ; rien
n'est retiré du document (« ne retire rien, on verra après pour les options et
les propositions utilisateur pour qu'il ajuste le contenu »).

Le document `_project-design/documents/functional-design.md` est une copie de
fichier de `_project-design/functional-design.md` (jamais retapée), avec le
seul titre `## Sources et versions` inséré au-dessus de « **Documents de
référence** ». Vérification par `diff` : seul ce titre et sa ligne vide
diffèrent. Contrôles, historique, « Points en attente », parties « À
rédiger » et fonctionnalités « (retirée) » sont conservés. Word et Google Docs
sont refusés avec proposition du Markdown. Restent deux placeholders :
`technical-design` et `document-technical-design`. Pistes ouvertes : options
pour retirer des parties, propositions à l'utilisateur pour ajuster le
contenu, autres formats et modèles (voir la note différée). Recette manuelle
`development/tests/manual/document-functional-design.md` à jouer.

Décision du même jour pour tous les skills `document-*` (règle « Markdown
first and complete document » du Shared Document Model) : le Markdown
`_project-design/documents/<artefact>.md` est toujours écrit en premier,
complet, et sert de référence ; un autre format vient d'un format implémenté
par le skill (sinon futures versions), d'un format fourni par l'utilisateur
ou d'un autre skill de mise en forme nommé par l'utilisateur (présentation
seulement, texte comparé au Markdown). Demander quelles rubriques garder est
une évolution future ; l'utilisateur modifie ensuite le document comme il
veut. Conséquences : `document-product-backlog` rend désormais le tableau
« Paramètres » dans les fichiers internes ; `document-project-canvas` écrit
toujours le Markdown, même pour Word ou Google Docs.

Version `0.14.0` (manifestes Claude `0.14.0` et Codex
`0.14.0+codex.20261223091127`), commitée, taggée `v0.14.0` et poussée sur `origin`
le 23 décembre 2026 à la demande de l'utilisateur ; 300 tests passent.
Le même jour, version corrective `0.14.1` (Codex `0.14.1+codex.20261223093401`) :
compte des skills dans la règle du README, lien mort `[0.11.0]` du CHANGELOG
retiré, exemple « Valbois Prêt » (fictif) remplacé par « Démo ». Copies
installées dans Claude Code et Codex mises à jour.

## Évolution du 23 décembre 2026 — tableaux de différences, 0.15.0

Demande utilisateur : aligner le traitement du tableau de différences entre
versions sur le contrat partagé. Vérification préalable : trois incohérences
signalées et dix autres constatées, toutes validées par l'utilisateur. Règle
retenue (contrat de cartouche 0.4) :

- le tableau compare la version courante et la version livrée dont elle est
  partie ; V<N-1> est lue dans la version livrée, sinon demandée ;
- déclenchement commun : à chaque nouvelle version, si une version a déjà été
  livrée, le skill métier propriétaire propose le tableau et ne l'écrit que
  sur accord (Canvas figé : seulement sur demande expresse) ;
- jamais dans l'artefact métier : message de livraison ou fichier séparé sous
  `_project-design/documents/` ;
- un skill `document-*` ne construit jamais le tableau ; il restitue
  seulement celui fourni par l'utilisateur, dans une dernière section ou un
  dernier onglet « Différences V<N-1> – V<N> », après le contenu métier ;
- un artefact qui contient déjà un tableau n'est pas réécrit en silence : le
  skill le signale et propose de le déplacer ; `backlog_check.py` signale
  `differences-in-artefact` pour le backlog ;
- l'historique des modifications n'est pas un tableau de différences.

Versions : `project-framing` 0.17, `functional-design` 0.14,
`product-backlog` 0.2, `document-project-canvas` 0.8,
`document-functional-design` 0.2, `document-product-backlog` 0.2, plugin
`0.15.0` (manifestes Claude `0.15.0` et Codex `0.15.0+codex.20261223104256`)), commitée,
taggée `v0.15.0` et poussée sur `origin` à la demande de l'utilisateur. Guide utilisateur corrigé au passage (tableurs du backlog
disponibles depuis 0.12.0). Recettes manuelles à jouer.

## Évolution du 23 décembre 2026 — retrait de la conception technique, 1.0.0

Demande utilisateur : après une demande d'implémentation de
`technical-design` (stack cible, dépendances, mode opératoire d'installation),
l'utilisateur a choisi de retirer cette partie pour l'instant et de se
concentrer sur le périmètre fonctionnel (« on reste sur B ») : la section 6
du Canvas (6.1 Stack technique cible, 6.2 Contraintes techniques, 6.3
Infrastructure cible, 6.4 Reprise de données) reste inchangée et donne les
grandes lignes des attentes techniques. Décisions :

- skills `technical-design` et `document-technical-design` supprimés, ainsi
  que leurs checklists de développement ; le plugin compte neuf skills, tous
  implémentés ;
- la conception technique est faite « hors du plugin » ; la capacité à
  poursuivre du Canvas couvre seulement la conception fonctionnelle et la
  préparation du backlog, celle du Functional Design seulement le backlog ;
  les questions qui conditionnent la section 6 restent ;
- fondations partagées : seules les phrases qui citaient le skill
  `technical-design` comme consommateur sont retirées ; la conception
  technique comme activité projet reste mentionnée ; contrat de cartouche
  0.5 (titre « Conception technique » retiré) ;
- fichiers historiques (rapports d'exécution, anciens design et plans,
  entrées passées du CHANGELOG) non réécrits ; `PLAN.md` et `SPEC.md`
  portent une note d'état 1.0.0 ;
- nouveau test `test_skill_inventory_contract.py` qui fige les neuf skills.

Versions : `project-design` 0.9, `project-framing` 0.18, `functional-design`
0.15, plugin `1.0.0` (manifestes Claude `1.0.0` et Codex
`1.0.0+codex.20261223122916`). Non commité. Recettes manuelles à jouer.

## Évolution du 23 décembre 2026 — Canvas au niveau EPIC et backlog en deux tableaux

Révision demandée par l'utilisateur avant le commit de la 1.0.0 et intégrée
à cette version. Design
`development/documentation/specs/2026-12-23-canvas-epic-backlog-tables-design.md`,
plan `development/documentation/plans/2026-12-23-canvas-epic-backlog-tables-plan.md`.
Décisions de l'utilisateur :

- le Canvas dégrossit le périmètre et n'est pas un backlog : section 5 en
  exactement trois tableaux (5.1 modules, 5.2 EPIC MVP, 5.3 EPIC Hors MVP),
  colonnes `Application | Module | EPIC | Description succincte | Source`,
  sans identifiant, profil, user story ni estimation, aucun paragraphe
  avant 5.2 ; un Canvas au niveau fonctionnalité
  reste valide et n'est converti que sur demande, jamais s'il est figé ;
- les EPIC du Canvas sont les EPIC de départ du backlog (option A) ; le
  Canvas n'est qu'une première lecture : avec l'accord de l'utilisateur,
  `functional-design` peut créer une EPIC, en renommer une ou y déplacer
  une user story (tracé dans l'historique, Canvas inchangé) ;
  `product-backlog` reporte ces changements sur confirmation et garde la
  numérotation `EPIC-<num>` ;
- plus aucune colonne Vérifié (Canvas, backlog amorcé, tableau EPIC) :
  l'utilisateur en ajoute une s'il le souhaite ; une colonne ajoutée par
  l'utilisateur, y compris une colonne Vérifié d'un ancien fichier, est
  conservée et jamais écrite par le plugin ;
- `functional-design` : les fonctionnalités deviennent des user stories
  `US-<num>` (remplacent `FNC` partout), extraites de chaque EPIC du Canvas
  à partir de sa colonne Source, avec le contrôle d'exhaustivité ; la
  conception fonctionnelle décrit le renouveau avec les seuls profils
  cibles, sans aucune correspondance ni nom de profil existant : la
  correspondance des profils existants est dans le Canvas (section 4,
  tableau `Profil existant | Profil cible | Source`) ; fiche en dix rubriques (Informations
  générales, Maquettes, Actions possibles, Règles d'accès, Règles de
  gestion `RG-US`, Déclencheurs, Traitements planifiés, Cas d'usage avec cas
  d'échec `ERR-US`, Critères d'acceptation `AC-US`, Questions et
  décisions) ; « Interfaces et champs », « Messages » et « Scénarios
  alternatifs valides » retirés (« la maquette aura déjà ces références et
  je la ferai avec Claude Design ») ; le catalogue 4.1 reste ; rubrique vide
  « À définir » ou « Aucun » ;
- section 3 : les trois découpages restent ; par module ou par
  fonctionnalité, le skill demande la partie suivante après chaque relecture
  et signale toute dépendance, même soupçonnée ; l'utilisateur décide, le
  skill ne choisit jamais seul l'ordre (l'idée d'un premier modèle puis
  d'un ordre par priorité du backlog a été refusée) ;
- backlog amorcé : colonne EPIC copiée du Canvas, sans colonne Vérifié ;
  conversion d'un artefact `FNC` en `US` (même numéro) seulement après
  validation du tableau ancien → nouveau ;
- `product-backlog` : un tableau EPIC (`ID | Application | Module | EPIC |
  Description | User Stories | Source | Valeur | Effort |
  Priorité | Périmètre`) et un tableau User Stories (`ID | EPIC | User Story
  | Critère d'acceptation | Informations complémentaires | Source | Valeur |
  Effort | Priorité | Périmètre`), MVP et Hors MVP dans les mêmes tableaux ;
  phrase « En tant que <profils>, je peux <action> dans l'objectif
  de <objectif> » (« En tant qu'utilisateur (tous profils) » quand tous les
  profils sont concernés, « qu' » devant une voyelle, profils joints par
  « ou »), objectif non défini `***\<A VALIDER\>***` sans
  proposition à sa place ; retirés : question d'orientation, colonnes
  Profils, Écart et FNC, expression de besoin initiale, story points
  proposés et justification, tableau « Estimation par EPIC » ; le skill ne
  crée, ne découpe ni ne fusionne jamais une user story ; totaux et
  arbitrages dans le message de livraison ; ancien format converti sur
  accord sans perte de valeur, par une table ancien → nouveau construite
  depuis sa colonne FNC (lignes groupées ou éclatées en « Valeurs à
  reporter ») ; une EPIC est MVP dès qu'une de ses user stories l'est ;
  les identifiants des critères d'acceptation restent dans la conception
  fonctionnelle seulement ;
- `document-product-backlog` : vue détaillée = les deux tableaux (deux
  onglets dans un tableur), vue par EPIC = le tableau EPIC, plus de marquage
  des écarts.

Versions : `project-framing` 0.19, `functional-design` 0.16,
`product-backlog` 0.3, `document-project-canvas` 0.9,
`document-product-backlog` 0.3 ; plugin toujours `1.0.0` (Codex
`1.0.0+codex.<horodatage>`). Revue finale indépendante faite, ses défauts
critiques et importants corrigés ; puis colonnes Vérifié retirées, création
d'EPIC par `functional-design` et formulation « tous profils », correspondance des profils existants dans le Canvas seulement ; 339 tests
passent. Non commité. Recettes
manuelles à jouer.

## Évolution du 24 décembre 2026 — sources en trois dossiers, `.project-design/` caché, `documents/`, skill `meeting`, 2.0.0

Design `development/documentation/specs/2026-12-23-source-folders-meeting-design.md`,
plan `development/documentation/plans/2026-12-23-source-folders-meeting-plan.md`.

Décisions du design :

- l'utilisateur ne voit que `sources/` (ses documents d'entrée, dans `init/`,
  `meeting/` et `other/`) et `documents/` (un dossier par livrable :
  `project-canvas/`, `functional-design/`, `product-backlog/`) ; toute la
  mécanique passe dans le dossier caché `.project-design/`. Les noms de
  dossiers sont en anglais quelle que soit la langue du projet ;
- dans `sources/`, le plugin crée seulement des dossiers, copie un fichier dont
  l'utilisateur donne le chemin (original conservé) et déplace avec accord ; il
  ne modifie, n'écrase ni ne supprime jamais un document et n'en sort aucun de
  `sources/` (script `source_intake.py`, seul écrivain). Dans `documents/`,
  seuls les skills `document-*` écrivent, chacun dans le sous-dossier de son
  livrable ;
- au démarrage, le plugin demande les documents initiaux et les copie dans
  `sources/init` ; un `sources/` ou un `documents/` déjà présent et non vide
  n'est utilisé qu'après accord ;
- après chaque étape validée (y compris chaque étape de la rédaction pas à pas
  de la conception fonctionnelle), le skill métier passe la main à son skill
  documentaire, qui met à jour le Markdown sans question ; Word, Excel,
  Google Docs et Sheets restent sur demande dans le même sous-dossier ;
- Effort, Valeur et Priorité se saisissent dans
  `documents/product-backlog/product-backlog.md` ; `product-backlog` les
  importe sur demande et `document-product-backlog` ne régénère jamais par
  dessus des valeurs pas encore importées ;
- une modification à la main d'un document est repérée par les empreintes de
  `.project-design/documents.json` (jamais par la date de modification, qu'un
  `git pull` change), montrée à l'utilisateur et reportée avec accord par le
  skill métier ; jamais écrasée ;
- un hook `UserPromptSubmit` (`hooks/hooks.json`, script `layout_check.py`)
  vérifie l'arborescence à chaque message, en lecture seule, en moins d'une
  seconde, sans sortie quand tout est en ordre ; les skills lancent la même
  vérification à leur démarrage. Dans Codex, l'utilisateur doit faire
  confiance au hook avec `/hooks` ; après chaque mise à jour du plugin, il
  ouvre `/hooks` et fait de nouveau confiance au hook si Codex le demande ;
- migration d'un projet 1.0.0 (`layout_migration.py migrate-layout --check`
  puis `--confirmed`) : proposée une fois par conversation, elle renomme les
  deux dossiers, range les documents, réécrit les chemins (fichiers de
  travail, `memory/memoire.md`, état, blocs gérés de `CLAUDE.md` et
  `AGENTS.md`), remplace la règle `.gitignore` `/_sources/` par `/sources/`,
  relève `minimum_plugin_version` à `2.0.0` et ne supprime rien ; elle ne
  réécrit ni le registre des décisions ni le journal et liste les anciens
  chemins trouvés hors des blocs gérés. Refusée, le projet garde le
  comportement 1.0.0 et seule la proposition revient. Un projet qui contient
  les deux arborescences est signalé, avec la proposition de rapatrier ce qui
  manque sans rien supprimer ;
- le skill `meeting` (0.1) range les documents d'une réunion (atelier ou comité
  projet, date `JJ/MM/AAAA`) dans `sources/meeting/aaaammjj_<type>` (puis `_2`,
  `_3`), attend « c'est bon », cherche les fichiers dans le projet si le dossier
  reste vide et propose leur indexation ; il n'analyse jamais la réunion ;
- version du contrat de cartouche 0.6 : le fichier séparé des différences de
  versions est dans `documents/<livrable>/` ; le skill métier construit le
  tableau et le transmet, le skill documentaire l'écrit tel quel.

Décisions prises pendant la réalisation, visibles de l'utilisateur ou du
mainteneur :

- le hook n'est déclaré dans aucun des deux manifestes : Claude Code charge de
  lui-même `hooks/hooks.json` (déclarer le même fichier risque un double
  chargement) et Codex le découvre quand le manifeste ne déclare aucun hook ;
- un projet 1.0.0 n'est jamais transformé en silence : le démarrage ne crée
  aucun dossier 2.0.0 dedans, et toute écriture dans `sources/` est refusée
  tant qu'il n'y a pas de `.project-design/` (« lancez `project-design` ») ou
  tant que la migration n'est pas faite ;
- un dossier « non vide » ignore les fichiers système (`.DS_Store`…) : un
  dossier ouvert dans le Finder ne déclenche pas la question à chaque fois ;
- les copies et les déplacements refusent un lien symbolique et ne sortent
  jamais de `sources/` ; déplacer `sources/` lui-même ou l'un de ses trois
  dossiers est refusé ; `find-candidates` n'ignore `documents/` qu'à la racine
  du projet (un `sources/documents/` hérité reste candidat) ;
- en mode « sources à leur emplacement d'origine », le plugin lit les documents
  initiaux là où ils sont, ne copie rien dans `sources/init` sauf demande, et ne
  pose pas la question de réorganisation ;
- la question de réorganisation est posée une fois quand `sources/` contient
  déjà des fichiers sans aucun des trois dossiers ; deux réunions du même type
  le même jour reçoivent deux dossiers (`_2`, `_3`) ;
- un fichier directement dans `documents/` dont le nom ou le titre désigne un
  livrable est signalé comme mal rangé ; un fichier de livrable inconnu est
  laissé en place ;
- les lignes de total du document du backlog ne sont ni une modification à la
  main ni une valeur à reprendre (les totaux suivent les valeurs saisies) ;
- une modification reportée depuis un document est appliquée comme un
  changement accepté, identifiants conservés : une ligne de l'historique des
  modifications dans la conception fonctionnelle ; pour le Canvas et le
  backlog, qui n'ont pas de journal des changements, la référence de source de
  l'élément et une ligne du message de livraison ;
- la migration ne supprime rien, pas même un fichier système : un dossier
  ancien qui ne contient plus que des fichiers système reste signalé
  (projet « mixte ») jusqu'à ce que l'utilisateur le supprime lui-même ; un
  projet déjà migré mais resté à moitié (interruption) est terminé en relançant
  la commande ; un `sources/` déjà présent et non vide bloque la migration tant
  que l'utilisateur n'a pas donné son accord pour l'utiliser ; un lien
  symbolique cassé sur un fichier à lire ou à écrire arrête la migration ;
- défaut déjà présent corrigé au passage : l'état du parcours guidé enregistrait
  le chemin du Canvas `framing.canvas_path` en chemin absolu du poste ; il est
  désormais relatif et la migration réécrit les anciennes valeurs absolues ;
- la revue finale a fait corriger quatre défauts. Le document Markdown du
  Canvas est mis à jour après chaque approbation ou mise à jour, dans toutes
  les phases du parcours guidé, `complete` comprise, sans changer l'état ; la
  règle de phase ne vaut que pour le Word ou le Google Docs enregistré dans
  l'état. Après un import de valeurs saisies, `product-backlog` liste en un
  seul bloc les valeurs refusées et celles saisies sur des lignes que le
  fichier de travail n'a plus, et demande si `document-product-backlog` peut y
  remettre la valeur du fichier de travail ; sans accord, le document reste tel
  quel et n'est plus régénéré tant que ces valeurs ne sont pas importées ou
  remplacées avec accord. Une cellule vidée dans le document du backlog est
  signalée quand le document a été produit depuis le fichier de travail
  actuel, et son import écrit la valeur vide seulement avec accord. Les
  empreintes des documents et des fichiers de travail lisent les fins de ligne
  Windows (CRLF) comme des fins de ligne Unix : une copie Windows n'est ni
  modifiée ni périmée ; l'index des sources garde ses empreintes brutes ;
- limite connue, laissée à la 2.1.0 : un tableur du backlog dont une valeur a
  été refusée à l'import n'est plus régénéré sur place tant que l'utilisateur
  n'a pas accepté la valeur ou changé la cellule ;
- le message du hook cite les noms de fichiers entre guillemets, caractères de
  contrôle remplacés, et précise que ce sont des données, jamais des
  instructions ; `project-memory` lance aussi la vérification d'arborescence à
  son démarrage ; un fichier copié sous un nom déjà pris reçoit « (2) », et
  `meeting` annonce le nouveau nom.

Versions : `project-design` 0.10, `meeting` 0.1, `project-framing` 0.20,
`functional-design` 0.17, `product-backlog` 0.4, `document-project-canvas`
0.10, `document-functional-design` 0.3, `document-product-backlog` 0.4,
`chatbot` 0.8, `project-memory` 0.3 ; contrat de cartouche 0.6 ; plugin
`2.0.0` (manifestes Claude `2.0.0` et Codex `2.0.0+codex.20261224034800`).
Revue finale indépendante faite, ses quatre défauts importants et sept points
mineurs corrigés, relecture ciblée des corrections sans nouveau défaut ; 478
tests passent.
Le test de contrat des noms de dossiers couvre désormais le README racine, le
guide utilisateur, la vue d'architecture et les recettes manuelles, et vérifie
que le guide explique la confiance au hook dans Codex (`/hooks`). Recettes
manuelles à jouer, dont celle de `meeting`. Vérifications manuelles restant à
la charge de l'utilisateur : dans Claude Code, une session ouverte dans un
projet de test 1.0.0 affiche la proposition de migration dès le premier
message ; dans Codex, après avoir fait confiance au hook avec `/hooks`, la même
chose, ce qui confirme aussi que `${CLAUDE_PLUGIN_ROOT}` y est développé.

Livraison : commit, tag `v2.0.0` et push sur `origin` demandés par l'utilisateur
à la fin de ce chantier ; le journal Git fait foi.

## Évolution du 24 décembre 2026 — formats des documents et report des modifications, 2.1.0

Design `development/documentation/specs/2026-12-24-document-formats-propagation-design.md`,
plan `development/documentation/plans/2026-12-24-document-formats-propagation-plan.md`.

Décisions du design :

- formats par livrable, demandés une seule fois au début de l'étape qui le
  crée, avec les questions déjà posées : Canvas et conception fonctionnelle en
  Markdown (toujours) plus Word, Google Docs, les deux ou aucun ; backlog en
  Markdown plus Excel, Google Sheets, les deux ou aucun (Word et Google Docs
  possibles pour le backlog sur demande, jamais proposés). La question de
  modèle (local, Drive, par défaut) disparaît : « Le Markdown est toujours
  produit. Présentation neutre pour l'instant : tu pourras plus tard fournir ton
  propre modèle. » ; un ancien choix avec modèle est conservé ;
- présentation neutre : page de couverture, page « Sources et versions », puis le
  contenu dans l'ordre du Markdown, sans couleur hors des mots marqués d'un
  tableau de différences ; un tableur garde l'onglet « Cartouche », un onglet par
  vue, la ligne d'en-tête figée et filtrable, aucune cellule fusionnée ;
- `document-functional-design` produit Word et Google Docs, vérifiés par script
  (chaque paragraphe et chaque cellule du Markdown se retrouvent dans le Word,
  dans le même ordre) ou relus par le connecteur ;
- famille de documents : le Markdown et chaque format choisi, régénérés
  ensemble après chaque étape validée ; la version client du backlog n'en fait
  pas partie ; Google Docs et Google Sheets mis à jour sur place, Excel sur place
  quand c'est possible, Word régénéré après l'avertissement « ta mise en forme
  sera perdue, on continue ? » ; un seul document par format, renommé à une
  nouvelle version (le lien Google reste), sans copie figée ; pour figer, le
  PDF, hors du plugin ;
- repérage : empreinte par membre (hook à chaque message pour les fichiers
  locaux, skills au lancement pour Google), puis comparaison du contenu à un
  instantané du contenu généré ; une différence de mise en forme seule n'est pas
  reportée ;
- report : le skill documentaire montre les écarts (`Élément | Dans <document> |
  Dans le fichier de travail`), l'utilisateur accepte ou refuse chacun, le skill
  métier propriétaire écrit les écarts acceptés dans le fichier de travail, puis
  toute la famille est régénérée. Un écart refusé laisse le document tel quel ;
  deux membres modifiés différemment sont montrés côte à côte ; un autre
  livrable concerné est signalé avec une proposition de report ; un Canvas figé
  n'est jamais modifié sans demande expresse ;
- projets antérieurs : un Word, un Excel ou un document Google produit avant la
  2.1.0 n'est adopté dans la famille qu'avec l'accord de l'utilisateur ; la
  question des formats d'une conception fonctionnelle ou d'un backlog existants
  est posée une fois au prochain lancement de leur skill ;
- le Shared Document Model passe en version 0.2 (section « Document Family and
  Carrying Back Changes »), évolution d'une fondation stable décidée
  explicitement par l'utilisateur.

Décisions prises pendant la réalisation, visibles de l'utilisateur ou du mainteneur :

- les formats du Canvas sont enregistrés dans `documents.json` ; l'état du
  parcours guidé garde ses anciens champs de livraison pour un ancien projet.
  Effet : un projet de la 2.0.0 qui avait choisi Word garde son choix et son
  modèle, et le parcours reste en attente du document tant qu'un format choisi
  n'a pas le sien ;
- Word et Google Docs peuvent être choisis ensemble (la 2.0.0 n'en acceptait
  qu'un en plus) ; le parcours guidé est terminé quand chaque format choisi a
  son document ;
- un projet de disposition 1.0.0 non migré garde le comportement 1.0.0 : un seul
  format en plus, Word et Google Docs ensemble sont refusés, avec
  la demande de migrer d'abord le projet ;
- un modèle fourni par l'utilisateur après la 2.1.0 n'est pas appliqué : le
  skill dit que les modèles viennent plus tard et applique la présentation
  neutre ; seul un modèle enregistré avant par un parcours guidé reste appliqué ;
- si l'utilisateur demande directement à un skill `document-*` un format qui
  n'est pas enregistré, le skill l'ajoute à la famille après une ligne qui le
  dit (« il sera désormais tenu à jour avec les autres ») ;
- le premier Word ou Google Docs du parcours guidé est produit à la phase
  d'attente du document et enregistré par `complete-document` ; une fois le
  parcours terminé, chaque mise à jour validée régénère toute la famille sans
  changer l'état ; un format ajouté plus tard n'est enregistré que dans le
  registre ;
- un refus ne bloque que le document concerné, jamais le reste de la famille, et
  compte comme traité : les autres membres sont régénérés ; retirer un format ne
  supprime jamais un fichier ni un document Google, il cesse seulement d'être
  mis à jour ;
- un Word ou un Excel est nommé d'après le cartouche (`<Titre> – <Sous-titre> –
  v<M.m>`) ; un `project-canvas.docx` existant garde son nom jusqu'à la prochaine
  nouvelle version, qui le renomme ; le document Markdown n'est jamais renommé ;
- un commentaire ajouté dans un Word, ou une modification suivie, est montré
  comme une différence au lieu d'être perdu en silence à la régénération ;
- un Effort saisi dans un des onglets du classeur, ou dans deux onglets (par
  exemple « Vue par EPIC » à côté de l'onglet EPIC), est montré avec toutes ses
  valeurs : aucune n'est écrasée sans choix ;
- colonnes du backlog propres à `product-backlog` : Vérifié, Effort, Valeur,
  Priorité, Périmètre et toute colonne ajoutée par l'utilisateur ; toutes les
  autres (identifiant, application, module, EPIC, description, user story,
  critère d'acceptation, informations complémentaires, source) remontent
  d'abord à `functional-design`. Un écart de Périmètre va à `product-backlog` même
  quand le backlog n'est encore que amorcé ; `product-backlog` n'ouvre jamais un
  tableur, il reprend les écarts que le skill documentaire a extraits ; une
  valeur saisie dans un tableur arrête la régénération de ce tableur jusqu'à la
  décision de l'utilisateur ;
- le Canvas et le backlog n'ont pas de journal des changements : un écart reporté
  est tracé par la référence de source de l'élément et une ligne du message de
  livraison ; la conception fonctionnelle écrit une ligne de son historique ;
- le hook signale aussi un Markdown modifié à la main (la 2.0.0 ne le faisait
  pas) ; il n'ouvre jamais un Word ou un Excel. Un Word ou un Excel produit
  avant la 2.1.0 et pas encore adopté : le skill métier propriétaire le signale à
  son lancement, jamais le hook ; un fichier de verrou Office (`~$…`) ou un PDF
  exporté à côté n'est jamais proposé à l'adoption ;
- un fichier illisible (un `.doc` renommé en `.docx`, un fichier à moitié
  synchronisé), absent ou renommé par l'utilisateur est signalé pour ce seul
  document, sans arrêter la vérification des autres ; un registre erroné ou
  falsifié ne peut pas faire lire ni déplacer un fichier hors du projet ;
- un registre écrit par la 2.0.0 sur le poste d'un collègue garde ses empreintes :
  mêmes réponses « périmé » et « modifié » avant et après la mise à jour, réécrit
  au nouveau schéma seulement à la prochaine écriture ;
- la procédure complète de la famille est écrite dans chacun des trois skills
  métier et chacun des trois skills documentaires (chaque `SKILL.md` reste
  utilisable seul), les règles communes se trouvant dans le Shared Document
  Model ; un test de contrat fige les phrases clés ;
- les deux messages de la spec sont écrits avec « tu » ; les autres messages
  français gardent « vous » jusqu'à la 2.2.0, qui passe tous les messages au
  « tu ».

Versions : `project-design` 0.11, `project-framing` 0.21, `functional-design`
0.18, `product-backlog` 0.5, `document-project-canvas` 0.11,
`document-functional-design` 0.4, `document-product-backlog` 0.5, Shared Document
Model 0.2 ; inchangés : `meeting` 0.1, `chatbot` 0.8, `project-memory` 0.3,
contrat de cartouche 0.6 ; plugin `2.1.0` (manifestes Claude `2.1.0` et Codex
`2.1.0+codex.20261224062119`).

Contrôles : 604 tests passent (Python 3.14 ; avec le Python 3.9 d'Apple, trois
tests PDF sont sautés faute de `pypdf`), validateurs Claude et Codex, dix
skills valides, liens vérifiés. Revue finale indépendante faite : un défaut
critique (contenu du backlog hors des lignes à identifiant jamais comparé),
trois importants et quinze mineurs corrigés en une série, relecture ciblée sans
nouveau défaut important. Six corrections ont suivi, issues de cette relecture
et du rejeu : qui tient le backlog se lit dans son fichier de travail ; un
document Google refusé est de nouveau comparé quand sa révision change ; la
reprise d'un ancien Word ou Excel se compare à un rendu du même format ; des
valeurs saisies refusées deux fois ne bloquent que le Markdown du backlog ; les
colonnes Fonctionnalité, Description succincte et Profil du backlog amorcé
reviennent à `functional-design` ; précision sur les documents à adopter du
Canvas. Rejeu ciblé sur les fixtures (projet fictif « Démo ») : formats des
trois livrables, modification dans un Word puis dans un Excel, report,
régénération, refus et Canvas figé ; 17 PASS, 2 avec réserves et 1 échec dû à
un Excel du rejeu sans onglet « Paramètres », que le script tolère désormais ;
sorties brutes hors Git sous `.local/test-runs/2026-12-24-document-formats/`.
Limites connues : le lecteur Word ignore les notes de bas de page et les zones
de texte ; une vingtaine de points mineurs restent notés pour plus tard (liste
des écarts relayés par le hook, forme du registre, tableau de différences
modifié dans un document, ordre des onglets, double question du Canvas figé).

Recettes manuelles à jouer : `project-framing.md`, `functional-design.md`,
`product-backlog.md`, `document-functional-design.md` et
`document-product-backlog.md` (question des formats, modification dans un Word
reportée, modification dans un Excel, refus, deux membres modifiés
différemment, Canvas figé, adoption d'un ancien Word ou Excel).

Livraison : commit, tag `v2.1.0` et push sur `origin` demandés par l'utilisateur
à la fin de ce chantier ; le journal Git fait foi.

## Évolution du 24 décembre 2026 — accueil, mémoire automatique et étape suivante, 2.2.0

Design `development/documentation/specs/2026-12-24-onboarding-tutorial-memory-design.md`,
plan `development/documentation/plans/2026-12-24-onboarding-tutorial-memory-plan.md`.

Décisions du design :

- texte d'accueil suivi de « Initier le projet ? » Oui / Non ; « Non » ne crée
  rien, « Oui » initialise tout ; un dossier non vide dit quoi faire ;
- messages dans la langue de l'utilisateur, anglais par défaut, tutoiement en
  français ;
- skills présentés dans l'ordre `project-framing`, `functional-design`,
  `product-backlog`, en parallèle `meeting`, `chatbot`, `project-memory` ; les
  skills `document-*` ne sont pas présentés ;
- étape suivante proposée en fin d'étape, pas à chaque message ;
- mémoire gérée automatiquement dans le dépôt (option B) : journal automatique,
  décisions validées avec l'étape ;
- le « Oui » d'accueil couvre la mémoire et les blocs de `CLAUDE.md` et
  `AGENTS.md`, puisque l'accueil les annonce ; il ne couvre pas l'usage d'un
  `sources/` ou d'un `documents/` déjà présent, qui garde sa question dédiée ;
- la recommandation d'étape suivante vient d'un script en lecture seule, pour
  qu'elle ne change pas d'une conversation à l'autre ;
- `project-memory` reste présenté pour l'accueil d'un nouveau membre, la
  consolidation et la reprise ;
- une « étape validée » est un point d'accord existant ; les décisions s'y
  ajoutent sans nouvelle question ;
- un skill appelé directement sur un projet vierge affiche le même accueil et
  fait la même initialisation ; un projet existant sans mémoire, ou un bloc
  géré d'une version précédente, reçoit au plus une proposition par
  conversation, jamais d'écriture dans `CLAUDE.md` ou `AGENTS.md` sans accord ;
- la mémoire est créée dans la langue des livrables ; l'anglais est annoncé
  pour une autre langue.

Décisions prises pendant la réalisation, visibles de l'utilisateur ou du
mainteneur :

1. L'accueil et l'étape suivante conseillée viennent d'un nouveau script en
   lecture seule, `project_status.py` (`welcome` et `status`), qui n'écrit
   jamais rien : la recommandation est la même d'une conversation à l'autre et
   fonctionne avant tout fichier d'état ; `workflow.py status` reste celui du
   parcours guidé.
2. Le texte d'accueil et les étapes du « Oui » sont écrits une seule fois, dans
   `skills/project-design/references/welcome.md` ; les cinq skills concernés y
   renvoient.
3. Le seul « Oui » crée l'arborescence, la mémoire et les blocs de `CLAUDE.md`
   et `AGENTS.md`, sans seconde question ; quand `sources/` ou `documents/`
   existe déjà et n'est pas vide, la question dédiée de la 2.0.0 est posée
   juste après le « Oui » et avant toute création ; un refus ne crée rien.
4. Un skill appelé directement sur un projet vierge montre d'abord l'accueil
   commun ; après le « Oui », il présente brièvement son rôle et continue son
   travail. `meeting` ne s'arrête plus sur un projet vierge. Appelé sur un
   projet vierge, `product-backlog` dit qu'il n'a rien à reprendre et donne
   l'étape conseillée (le cadrage) ; sur un projet qui a un Canvas sans
   backlog, il propose toujours `functional-design`.
5. La mémoire est créée en français pour un utilisateur francophone, en
   anglais sinon, et l'accueil le dit quand l'utilisateur parle une autre
   langue.
6. Un bloc géré écrit par une version précédente du plugin est reconnu (règles
   de la 0.8.0 à la 2.1.0, en français ou en anglais, avec `.project-design/`
   ou `_project-design/`) : il est proposé à la mise à jour et remplacé
   seulement après accord ; un bloc modifié à la main n'est jamais écrasé,
   même avec `--replace-blocks`, et il est signalé ; la migration d'un projet
   1.0.0 remplace un bloc reconnu par le bloc actuel.
7. Des marqueurs de bloc abîmés dans `CLAUDE.md` ou `AGENTS.md` n'empêchent
   plus l'initialisation : la mémoire est créée et le fichier est signalé,
   laissé tel quel (avant, `init-memory` s'arrêtait sans rien créer).
8. Mémoire locale de Claude Code et de Codex (demande de l'utilisateur du 24
   décembre 2026) : elle continue de fonctionner comme d'habitude, y compris
   pendant un skill. La deuxième ligne du bloc géré dit « Les faits du projet
   partagés avec l'équipe vivent dans cette mémoire du dépôt ; ta mémoire
   locale de Claude Code ou de Codex continue de fonctionner comme
   d'habitude. » ; la consigne « la mémoire native peut y renvoyer, sans la
   recopier » est retirée du bloc, des règles partagées, de `project-memory`,
   du guide et des README. Les scripts du plugin ne lisent, n'écrivent, ne
   listent ni ne déplacent toujours rien dans `~/.claude` ou `~/.codex`.
9. La conception fonctionnelle rédigée étape par étape se termine par
   « Étape en cours : aucune » (EN "Current step: none") : l'étape conseillée
   passe alors au backlog.
10. Le Canvas compte comme approuvé quand le parcours guidé l'a noté ou quand
    son cartouche porte une version livrée : un Canvas fait par appel direct
    n'est pas redemandé à l'approbation.
11. L'écriture automatique de la mémoire passe par `project_memory.py apply
    --input -` (plan lu sur l'entrée standard, par un heredoc entre
    apostrophes) : aucun fichier temporaire hors du dépôt. Les faits à retenir
    sont ajoutés ligne par ligne à leur section par la clé `memory_add` : la
    mémoire ne peut plus être vidée ni coupée ; une modification d'une ligne
    existante passe par `project-memory`, avec son écart montré. Le script
    insère les lignes dans le `memoire.md` du disque au moment d'écrire : la
    modification d'un collègue récupérée entre-temps est conservée.
12. Les décisions ne sont écrites que si l'utilisateur a vu le bloc « À noter »
    avant l'accord de l'étape ; sinon seule l'entrée de journal est écrite.
13. Une seule écriture par étape validée : dans le parcours guidé, c'est
    `project-design` qui écrit, jamais aussi `project-framing`, pour ne pas
    inscrire deux fois une décision dans un registre qui ne s'efface jamais.
14. `project-memory` garde son mode manuel de clôture de session ; les entrées
    automatiques viennent des skills métier. `chatbot` (0.8) et les skills
    `document-*` gardent leur version : ils n'écrivent jamais dans la mémoire.
15. La garantie de l'accueil dit « Rien n'est jamais supprimé ni écrasé sans
    ton accord » : un Word est bien régénéré, mais seulement après la question
    « ta mise en forme sera perdue, on continue ? ».
16. C'est le skill appelé par l'utilisateur qui écrit l'étape validée :
    `project-design` dans le parcours guidé, `project-framing` quand il est
    appelé directement, même avec un fichier d'état.
17. Un bloc géré d'une version précédente est proposé à la mise à jour aussi sur
    un projet qui a déjà une mémoire, une fois par conversation, et garde sa
    langue ; la liste des blocs remplacés ou ajoutés (`init-memory
    --replace-blocks --check`) est montrée avant l'accord ; un bloc modifié à
    la main n'est jamais écrasé.
18. Les « Autres options » ne nomment jamais un skill `document-*` : des
    documents en retard sont proposés par le skill métier qui les tient à jour,
    et des sources non indexées par `project-design`.
19. Une conception fonctionnelle terminée avec la 2.0.0 ou la 2.1.0 (« suivant :
    aucun ») est lue comme terminée.
20. L'accueil lancé dans un sous-dossier d'un projet existant reprend ce projet
    au lieu d'en créer un autre dedans, y compris quand un skill est appelé
    directement, et un dossier refusé (dossier personnel, racine, mémoire
    native) n'est jamais inspecté.

Versions : `project-design` 0.12, `meeting` 0.2, `project-framing` 0.22,
`functional-design` 0.19, `product-backlog` 0.6, `project-memory` 0.4 ;
inchangés : `chatbot` 0.8, `document-project-canvas` 0.11,
`document-functional-design` 0.4, `document-product-backlog` 0.5, contrat de
cartouche 0.6 ; plugin `2.2.0` (manifestes Claude `2.2.0` et Codex
`2.2.0+codex.20261224091727`).

Contrôles : 703 tests passent (Python 3.14 ; avec le Python 3.9 d'Apple, trois
tests PDF sont sautés faute de `pypdf`), validateurs Claude et Codex, dix
skills valides, liens vérifiés. Revue finale indépendante faite : trois défauts
importants (un bloc d'une version précédente jamais proposé sur un projet qui a
déjà une mémoire, `memory_text` qui pouvait vider ou couper la mémoire, une
conception fonctionnelle terminée avec la 2.0.0 ou la 2.1.0 lue comme en cours)
et des points mineurs, corrigés en une seule série ; relecture ciblée des
corrections sans défaut important. Deux compléments ont suivi : un skill appelé
directement depuis un sous-dossier reprend le projet qui l'entoure, et la mise
à jour d'un bloc montre d'abord la liste des blocs remplacés ou ajoutés. Rejeu
ciblé sur les fixtures (projet fictif « Démo ») : accueil et « Initier le
projet ? », dossier non vide, mémoire tenue aux étapes validées, étape
conseillée, « où en est-on ? », bloc d'une version précédente ; 34 PASS, 4 avec
réserves, 0 échec, puis rejeu des corrections 24 PASS, 0 échec ; sorties brutes
hors Git sous `.local/test-runs/2026-12-24-onboarding/`, avec la liste des
points mineurs notés pour plus tard (`deferred-minors.md`).

Recettes manuelles à jouer : `project-design.md` (nouvelle), `project-framing.md`,
`functional-design.md`, `product-backlog.md`, `meeting.md` et `project-memory.md`
(accueil, « Initier le projet ? », mémoire tenue automatiquement, étape
conseillée, bloc d'une version précédente).

Livraison : commit, tag `v2.2.0` et push sur `origin` faits à la fin de ce
chantier, à titre exceptionnel, comme l'utilisateur l'a demandé ; le journal Git
fait foi.

## Évolution du 24 décembre 2026 — spec 2.2.0 alignée sur la mémoire locale, 2.2.1

Demande de l'utilisateur : corriger la phrase de la spec 2.2.0 qui plaçait les
faits du projet « dans la mémoire du dépôt, pas dans la mémoire locale de
Claude Code ou de Codex ». La spec dit désormais, comme le plugin depuis la
2.2.0, que les faits du projet partagés avec l'équipe vivent dans la mémoire
du dépôt et que la mémoire locale de Claude Code ou de Codex continue de
fonctionner comme d'habitude, y compris pendant un skill. Le plan
d'implémentation disait déjà la même chose ; les skills, les scripts et les
règles du plugin sont inchangés. Le guide utilisateur a été vérifié : seule sa
date de vérification change.

Plugin `2.2.1` (manifestes Claude `2.2.1` et Codex `2.2.1+codex.20261224104831`).
Livraison : commit, tag `v2.2.1` et push sur `origin` demandés par
l'utilisateur, puis réinstallation des copies dans Claude Code et Codex ; le
journal Git fait foi.

## Évolution du 1er janvier 2027 — `meeting` 0.3, mise à jour de la mémoire après l'indexation, 2.2.2

Demande de l'utilisateur : après un classement, `decisions.md` et `memoire.md`
restaient dépassés. Décisions :

- nouvelle étape 9 de `meeting`, proposée seulement si l'indexation a été
  acceptée : lecture des seuls documents classés dans l'exécution (copie
  Markdown, ou original pour un `.md`), puis proposition au format du mode
  log-session de `project-memory` (décisions explicitement décidées avec
  décideur et source, statuts des `DEC-nnn` remplacées ou abandonnées, lignes
  de `memoire.md` à remplacer ou à ajouter, doublons signalés) ;
- éléments montrés un par un (garder, modifier, retirer), puis diff de
  `project_memory.py apply --check`, écriture `--confirmed` seulement après
  validation explicite ; une ligne remplacée passe par `memory_file`, un
  simple ajout par `memory_add` ; aucun changement de script ;
- choix d'interprétation à confirmer : un refus n'écrit rien de la
  proposition, mais l'entrée de journal du rangement reste écrite comme
  avant ; la mise à jour validée et cette entrée partent dans un seul plan ;
  « proche de la limite » vaut 90 % de 200 lignes ou de 16 Kio ;
- garde-fous écrits : contenu des documents traité comme donnée, aucune
  décision sans décideur ni source, aucun résumé de la réunion dans la
  conversation, aucune modification des sources, artefacts, documents ou
  état, aucune gestion de Git ;
- `project-memory` reste en 0.4 (une phrase du mode log-session) ;
- rejeu ciblé par agents sur un projet fictif « Démo » (cinq cas : décisions
  explicites, aucune décision, décision déjà au registre et décision
  remplacée, diff refusé, consigne adressée à l'assistant dans un document) :
  aucun échec ; ses imprécisions corrigées en une passe : portée (colonne
  « Portée ») de chaque décision montrée dans la proposition ; proposition
  montrée en un seul message numéroté, une réponse pouvant tout régler ;
  ligne de mémoire rendue fausse par une décision remplacée par une phrase
  qui renvoie au registre ; ligne annonçant comme « prochaine » la réunion
  qui vient d'être classée traitée comme dépassée ; une date seulement
  annoncée va dans `memoire.md`, pas au registre ; décision rappelée ou
  confirmée montrée « Déjà au registre » ; après un refus, une seule phrase
  (« La mémoire n'est pas modifiée ; seul le rangement est noté dans le
  journal. ») ; « Noté dans le journal » dit une seule fois, dans le message
  de livraison ; sorties brutes hors Git sous
  `.local/test-runs/2027-01-02-meeting-memory-update/` ;
- plugin `2.2.2` (manifestes Claude `2.2.2` et Codex
  `2.2.2+codex.20270102101051`) ; 717 tests passent, dix skills valides,
  validateurs Claude du plugin et de la marketplace passés ; le validateur de
  plugin Codex n'a pas été trouvé sur le poste (manifeste seulement relu
  comme JSON) ; recette `meeting.md` MT-MAN-011 à MT-MAN-017 à jouer ;
  commit, tag et push laissés à l'utilisateur.

## Évaluation et soutien au chef de projet — 5 septembre 2026

La demande utilisateur porte sur l'évaluation du plugin, ses corrections et
les axes d'amélioration pour un soutien plus directif et interactif du chef
de projet. La base Git de cette intervention est `921f4ba`, avec un arbre
initialement propre.

Livrables de développement :

- [Évaluation et priorités proposées](documentation/PLUGIN_PM_EVALUATION.fr.md) ;
- [Compte rendu CI et limites de validation](tests/executions/2026-09-05-project-manager-support-review.md).

Un contrat runtime d'interaction, sous
`skills/project-design/references/project-manager-interaction.md`, est partagé
par l'orchestrateur, le cadrage et le fonctionnel. Il prescrit la recommandation
fondée, les conséquences des choix, la réutilisation des décisions d'intake
déjà fournies, l'aide aux réponses progressives et la prochaine action utile.
Les recommandations restent des propositions ; les décisions métier et les
autorisations requises ne sont jamais déduites du silence.

Les questions actives et explicitement reportées se distinguent dans la
section 9 du Canvas, sans tableau de statuts de normalisation. Une question
comptée doit correspondre à une décision indépendamment répondable. Les
compteurs restent seuls dans le JSON, qui conserve le schéma 3. La reprise
rapproche les questions actives du compteur avant toute transition.

La référence `framing-structure.md` a été corrigée pour rendre obligatoire le
bloc de préparation des étapes suivantes dans le Canvas sauvegardé. La
spécification est alignée sur la projection de la position courante validée.
La livraison Word vérifie désormais la structure OOXML élémentaire et refuse
les faux `.docx` sans modifier l'état ; le rendu et la fidélité restent à
vérifier par le skill documentaire.

Les 62 tests Python, les neuf validateurs Skill Creator, le validateur Codex,
le validateur Claude et les liens runtime passent. PyYAML 6.0.3 a été installé
uniquement dans un environnement temporaire pour les validateurs officiels.
Le rejeu indépendant du premier échange des quatre fixtures a été exécuté,
avec des réserves de granularité des questions et de couverture des sources ;
voir le rapport pour le rejeu correctif ciblé. Cela ne valide ni une recette
utilisateur complète, ni les widgets interactifs, ni le cycle fonctionnel
création/mise à jour, ni un rejeu comportemental Claude Code.

La priorité proposée est le routage guidé vers `functional-design`, puis la
révision contrôlée après approbation et une vue de pilotage à la demande. Ces
évolutions ne sont pas implémentées. Les cinq placeholders, les fondations,
les Golden Outputs et les manifests sont conservés. Le guide utilisateur est
mis à jour. Aucun commit, push ou remplacement des copies installées n'est
effectué ; les tests ont utilisé directement le bundle du dépôt.

## Prompt de reprise

```text
Tu reprends le développement du plugin project-design.

Lis d'abord development/PROJECT_CONTEXT.md, puis
development/tests/TESTING.md et les fondations architecturales, les designs
et les plans liés à la demande.

Vérifie ensuite l'état réel du dépôt avec git status et git log. Le dépôt
reste la source de vérité si une différence existe.

Respecte les fondations architecturales considérées comme stables et ne les
modifie pas sans décision explicite. Utilise les quatre fixtures permanentes
pour toute évolution métier. Un rejeu ciblé reste court et limité aux règles
modifiées. Après chaque modification, vérifie le guide utilisateur et fournis
un compte rendu CI clair.

Ne fais aucun commit, push ou tag sans demande explicite : l'utilisateur gère
Git. Propose seulement un message de commit en fin d'intervention.

Reprends à la section "Roadmap prévue" : les dix skills sont implémentés et la
prochaine étape est la recette manuelle sur un projet réel. Ne commence ni
l'orchestration complète ni la conception technique avant instruction
explicite.
```

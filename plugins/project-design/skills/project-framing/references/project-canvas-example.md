# Short Fictional Project Canvas Example

This example illustrates the structure, headings, columns, and writing rules
of a Project Canvas. Its project, organization, documents, and figures are
fictional. It is not a Golden Output, a fixture result, or a source of
reusable project facts. The Verified column is empty, as produced by
`project-framing`, and no version has been delivered yet: the version history
stays empty until the user decides to create the first version.

---

# Project Canvas — Démo

| Propriété | Valeur |
|---|---|
| Titre | Project Canvas |
| Sous-titre | Démo |
| Version | Aucune version transmise |
| Date de la version | Aucune version transmise |

**Documents de référence**

| Document | Description du document | Date |
|---|---|---|
| Cahier des charges de l'outil de réservation des salles | Besoins, périmètre et contraintes de l'outil exprimés par le centre. | 15/01/2026 |
| Tableur partagé des réservations | Réservations saisies par l'équipe d'accueil, un onglet par année. | À préciser |

**Versions successives**

| Version | Date de livraison | Commentaire |
|---|---|---|

Ce document est la carte d'identité du projet Démo, l'outil de réservation des
salles du centre associatif des Tilleuls. Il rassemble ce que l'on sait du
projet à partir des documents de référence et des échanges avec le centre.

C'est un premier travail, mené en avant-vente. Il sera enrichi si le projet est
remporté. Son objectif : que l'équipe soit opérationnelle dès le lancement,
sans relire tout le dossier.

Le document comprend dix parties :

1. **Contexte métier** : le centre, ses volumes et la gestion actuelle des réservations.
2. **Objectifs et valeur attendue** : ce que l'outil doit apporter.
3. **Parties prenantes** : qui intervient au centre et à l'extérieur.
4. **Utilisateurs** : les populations et leurs usages.
5. **Périmètre fonctionnel** : les modules et les fonctionnalités, avec le MVP et le hors MVP.
6. **Contraintes techniques** : stack cible, contraintes, infrastructure, reprise de données.
7. **Risques**.
8. **Décisions**, à compléter lors du Sprint 0.
9. **Questions** posées au centre et réponses apportées.
10. **Critères de succès**.

## 1. Contexte métier

### 1.1 Organisation

Le centre associatif des Tilleuls met six salles à la disposition d'environ
40 associations selon le cahier des charges (43 inscrites dans le tableur en
2026).

### 1.2 Système existant

Les demandes arrivent par courriel. L'équipe d'accueil les reporte dans un
tableur partagé (Cahier des charges de l'outil de réservation des salles, §1.2 p.3).

### 1.3 Problèmes avérés

- Doubles réservations dues au rapprochement manuel des disponibilités (Cahier des charges de l'outil de réservation des salles, §1.3 p.3).

## 2. Objectifs et valeur attendue

- Supprimer les doubles réservations confirmées.
- Donner aux associations une visibilité sur le traitement de leur demande.

## 3. Parties prenantes

**Centre des Tilleuls, maître d'ouvrage**

- La direction, qui porte le projet.
- L'équipe d'accueil et l'équipe logistique.

## 4. Utilisateurs

### 4.1 Populations

| Population | Volume cible indicatif | Usage principal |
|---|---|---|
| Agents d'accueil | 3 | Traitement des demandes et tenue des salles. |
| Responsables associatifs | ~40 | Dépôt et suivi des demandes de leur association. |

## 5. Périmètre fonctionnel

### 5.1 Liste des modules

| Application | Module |
|---|---|
| Démo | Accès |
| Démo | Administration et paramétrage |
| Réservations | Demandes |

Le détail des pages de chaque fonctionnalité figure dans la colonne Source des tableaux suivants.

### 5.2 MVP : Démo V1

La colonne Vérifié indique les lignes contrôlées dans les sources par l'équipe : Oui, Non, ou Partiel quand une ligne vérifiée a été fusionnée avec une ligne non vérifiée.

La colonne Profil reprend les profils du cahier des charges (§3.1 p.6) : le profil « lecture » n'apparaît que sur les fonctions de consultation ; les paramètres sont gérés par l'Administrateur.

Les paramétrages et référentiels sont centralisés dans le module Administration et paramétrage. Les exports simples sont intégrés à la ligne de liste correspondante.

| Application | Module | Fonctionnalité | Description succincte | Profil | Source | Vérifié |
|---|---|---|---|---|---|---|
| Démo | Accès | S'authentifier | • Identifiant et mot de passe<br>• Code de vérification par courriel | • Administrateur<br>• Agent d'accueil<br>• Agent d'accueil lecture<br>• Responsable associatif | • Cahier des charges de l'outil de réservation des salles (§4.1 p.8) |  |
| Démo | Administration et paramétrage | Gérer le référentiel des salles | • Lister, créer, éditer et archiver une salle<br>• Capacité et équipements | • Administrateur | • Cahier des charges de l'outil de réservation des salles (§4.4 p.11) |  |
| Réservations | Demandes | Créer une demande de réservation | • Choix d'une salle et d'un créneau libres<br>• Demande créée à l'état « En attente » | • Responsable associatif | • Cahier des charges de l'outil de réservation des salles (§4.2 p.9)<br>• Tableur partagé des réservations (onglet 2026, colonnes A-F) |  |
| Réservations | Demandes | Lister et filtrer les demandes | • Filtres : salle, période, état<br>&nbsp;&nbsp;◦ un responsable associatif ne voit que son association<br>• Export CSV de la liste filtrée | • Administrateur<br>• Agent d'accueil<br>• Agent d'accueil lecture<br>• Responsable associatif | • Cahier des charges de l'outil de réservation des salles (§4.2 p.9-10) |  |
| Réservations | Demandes | Annuler une réservation acceptée | • Jusqu'à 48 heures avant le créneau, qui redevient libre | • Responsable associatif | • Échange avec le centre du 3 mars 2026 |  |
| Réservations | Demandes | Notifier les événements de demandes | • Accusé de réception, acceptation, refus | • Traitement automatique | • Cahier des charges de l'outil de réservation des salles (§4.3 p.10) |  |

### 5.3 Hors MVP

Le centre a retiré le paiement en ligne des réservations, initialement prévu au cahier des charges (§4.5 p.12 ; question 2).

Le cahier des charges exclut la gestion du matériel prêté avec les salles (§2.3 p.5).

| Application | Module | Fonctionnalité | Description succincte | Profil | Source | Vérifié |
|---|---|---|---|---|---|---|
| Réservations | Demandes | Synchroniser les réservations avec un agenda partagé | • Option proposée par le candidat | • À définir | • Proposition du candidat, non décrite dans les documents fournis |  |

## 6. Contraintes techniques

### 6.1 Stack technique cible

- Back : Symfony.
- Base de données : PostgreSQL.

### 6.2 Contraintes techniques à respecter

**Sécurité et souveraineté**

- Données hébergées en France (Cahier des charges de l'outil de réservation des salles, §5.1 p.14).

### 6.3 Infrastructure cible

À définir.

### 6.4 Reprise de données

**Environnement source**

- Tableur partagé des réservations.

**Périmètre**

- Seules les réservations à venir sont reprises (question 1).

## 7. Risques

| Risque | Impact | Solution |
|---|---|---|
| Disponibilités des salles non tenues à jour | Doubles réservations malgré le nouvel outil | Proposition (sans source projet) : mise à jour hebdomadaire des disponibilités par l'équipe logistique. |

## 8. Décisions

*Cette partie sera complétée lors de la phase d'élaboration du Sprint 0.*

| Thème | Décision |
|---|---|

## 9. Questions

| N° | Application | Module | Question | Réponses apportées |
|---|---|---|---|---|
| 1 | Général | Reprise des données | Faut-il reprendre les réservations passées du tableur ? | Non : seules les réservations à venir sont reprises. |
| 2 | Réservations | Demandes | Le paiement en ligne prévu au cahier des charges (§4.5 p.12) est-il attendu dans le MVP ? | Non, le centre le retire du projet. |
| 3 | Réservations | Demandes | Quel mode d'approbation des demandes doit être retenu pour le MVP ?<br>Le cahier des charges prévoit une validation par l'accueil (p.9) ; le tableur montre une acceptation automatique. | À apporter |

## 10. Critères de succès

- Aucune double réservation confirmée après la mise en service.

Indicateurs quantitatifs d'adoption et de satisfaction : à définir.

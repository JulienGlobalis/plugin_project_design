# Short Fictional Product Backlog Example

Fictional project « Démo » (room reservations for associations). It shows
the layout and the rules, never facts to reuse. The first block is the
inventory 2.1 the backlog derives from; the second is the backlog in US
orientation; the third is the same backlog in EPIC orientation.

## Inventory 2.1 of the Functional Design

```markdown
### 2.1 Produits, modules et fonctionnalités

| Application | Module | Fonctionnalités |
| --- | --- | --- |
| Réservations | Demandes | • [FNC-001](#31-fnc-001--déposer-une-demande) — Déposer une demande<br>• [FNC-002](#32-fnc-002--consulter-ses-demandes) — Consulter ses demandes<br>• [FNC-003](#33-fnc-003--annuler-une-demande) — Annuler une demande |
| Réservations | Salles | • [FNC-004](#34-fnc-004--consulter-le-planning) — Consulter le planning |
| Administration | Salles | • [FNC-005](#35-fnc-005--gérer-les-salles) — Gérer les salles |
```

## US Orientation

```markdown
# Product Backlog — Démo

| Propriété | Valeur |
|---|---|
| Titre | Product Backlog |
| Sous-titre | Démo |
| Version | Aucune version transmise |
| Date de la version | Aucune version transmise |

**Documents de référence**

| Document | Description du document | Date |
|---|---|---|
| Conception fonctionnelle — Démo | Comportement détaillé des fonctionnalités | Aucune version transmise |
| Cahier des charges Démo | Besoin initial de la fédération | 02/09/2026 |
| Compte rendu de l'atelier du 12/09/2026 | Arbitrages sur les annulations | 12/09/2026 |

**Versions successives**

| Version | Date de livraison | Commentaire |
|---|---|---|

Géré par `product-backlog` depuis le 20/10/2026. Les lignes dérivent de
l'inventaire 2.1 de la conception fonctionnelle. Les colonnes Valeur, Effort
et Priorité sont remplies par l'utilisateur. Le tableau « Estimation par
EPIC » porte une estimation globale qui ne s'additionne pas avec l'effort
ligne à ligne.

**Paramètres**

| Paramètre | Valeur |
|---|---|
| Gestion | Géré par `product-backlog` depuis le 20/10/2026 |
| Repère de synchronisation | Historique de la conception fonctionnelle, ligne du 18/10/2026 |
| Orientation | US |
| Périmètre | MVP et Hors MVP |
| Colonnes | Colonnes par défaut |
| Échelles | Effort : jours idéaux ; Valeur : MoSCoW ; Priorité : 1 à 5 |
| Ordre des profils | Responsable associatif, Gestionnaire |
| Expression de besoin initiale | Cahier des charges Démo |
| Légende des écarts | Astérisque rouge = Nouveau ; texte bleu = Enrichi |
| Publics cibles | Associations : Responsable associatif ; Fédération : Gestionnaire |

## MVP

| ID | Application | Module | EPIC | Profils | User Story | Objectif | Informations complémentaires | Écart | FNC | Source | Valeur (MoSCoW) | Effort (jours idéaux) | Priorité (1 à 5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US-001 | Réservations | Demandes | Gérer ses demandes | Responsable associatif | Lister ses demandes | Suivre l'avancement de ses réservations | Type : liste/filtre<br>• Filtre par état |  | FNC-002 | Cahier des charges Démo (§3.2 p.6) |  |  |  |
| US-002 | Réservations | Demandes | Gérer ses demandes | Responsable associatif | Consulter le détail d'une demande | Proposition (sans source projet) : vérifier les informations transmises avant l'examen | Type : écran de consultation |  | FNC-002 | Cahier des charges Démo (§3.2 p.6) |  |  |  |
| US-003 | Réservations | Demandes | Gérer ses demandes | Responsable associatif | Déposer une demande | Réserver une salle pour une activité | Type : écran de saisie<br>• Règles : RG-001 une demande porte sur une seule salle |  | FNC-001 | Cahier des charges Démo (§3.1 p.5) | Must | 3 | 1 |
| US-004 | Réservations | Demandes | Gérer ses demandes | Responsable associatif | Annuler une demande | Libérer la salle | Type : changement de statut, envoi de courriel<br>• Règles : annulation possible jusqu'à 48 h avant | Nouveau | FNC-003 | Compte rendu de l'atelier du 12/09/2026 (00:14:20) |  |  |  |
| US-005 | Réservations | Salles | Consulter les salles | Responsable associatif | Consulter le planning des salles | Choisir un créneau libre | Type : écran de consultation, recherche | Enrichi | FNC-004 | Cahier des charges Démo (§3.3 p.7)<br>Compte rendu de l'atelier du 12/09/2026 (00:31:05) |  |  |  |

## Hors MVP

| ID | Application | Module | EPIC | Profils | User Story | Objectif | Informations complémentaires | Écart | FNC | Source | Valeur (MoSCoW) | Effort (jours idéaux) | Priorité (1 à 5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US-006 | Administration | Salles | Gérer les salles | Gestionnaire | Gérer les salles | Tenir à jour l'offre de salles | Type : liste/filtre, écran de saisie, suppression |  | FNC-005 | Cahier des charges Démo (§4.1 p.9) |  |  |  |

## Estimation par EPIC

| Module | EPIC | Nb d'éléments | Effort (jours idéaux) | Story points proposés | Justification | Hypothèses / commentaire |
|---|---|---|---|---|---|---|
| Demandes | Gérer ses demandes | 4 |  | Proposition (sans source projet) : 5 | Proposition (sans source projet) : une liste, un détail, un formulaire et un changement de statut avec courriel | Élément de référence : US-001 à 1 point |
| Salles | Consulter les salles | 1 |  | Proposition (sans source projet) : 2 | Proposition (sans source projet) : planning en lecture avec recherche |  |
| Salles | Gérer les salles | 1 |  | Proposition (sans source projet) : 3 | Proposition (sans source projet) : liste, formulaire et suppression | Hors MVP |
| **Total** |  | **6** |  |  |  |  |
```

## EPIC Orientation

```markdown
# Product Backlog — Démo

| Propriété | Valeur |
|---|---|
| Titre | Product Backlog |
| Sous-titre | Démo |
| Version | Aucune version transmise |
| Date de la version | Aucune version transmise |

**Documents de référence**

| Document | Description du document | Date |
|---|---|---|
| Conception fonctionnelle — Démo | Comportement détaillé des fonctionnalités | Aucune version transmise |
| Cahier des charges Démo | Besoin initial de la fédération | 02/09/2026 |
| Compte rendu de l'atelier du 12/09/2026 | Arbitrages sur les annulations | 12/09/2026 |

**Versions successives**

| Version | Date de livraison | Commentaire |
|---|---|---|

Géré par `product-backlog` depuis le 20/10/2026. Les valeurs saisies sur
US-003 ne tiennent pas sur une ligne d'EPIC : elles sont dans « Valeurs à
reporter ».

**Paramètres**

| Paramètre | Valeur |
|---|---|
| Gestion | Géré par `product-backlog` depuis le 20/10/2026 |
| Repère de synchronisation | Historique de la conception fonctionnelle, ligne du 18/10/2026 |
| Orientation | EPIC |
| Périmètre | MVP et Hors MVP |
| Colonnes | Colonnes par défaut |
| Échelles | Effort : jours idéaux ; Valeur : MoSCoW ; Priorité : 1 à 5 |

## MVP

| ID | Application | Module | EPIC | Profils | User Story | Objectif | Informations complémentaires | Écart | FNC | Source | Valeur (MoSCoW) | Effort (jours idéaux) | Priorité (1 à 5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EPIC-001 | Réservations | Demandes | Gérer ses demandes | Responsable associatif | • US-001 Lister ses demandes<br>• US-002 Consulter le détail d'une demande<br>• US-003 Déposer une demande<br>• US-004 Annuler une demande | Suivre, déposer et annuler ses réservations | Type : liste/filtre, écran de consultation, écran de saisie, changement de statut, envoi de courriel<br>• Règles : RG-001 une demande porte sur une seule salle | US-004 : Nouveau | FNC-001<br>FNC-002<br>FNC-003 | Cahier des charges Démo (§3.1-3.2 p.5-6)<br>Compte rendu de l'atelier du 12/09/2026 (00:14:20) |  |  |  |
| EPIC-002 | Réservations | Salles | Consulter les salles | Responsable associatif | • US-005 Consulter le planning des salles | Choisir un créneau libre | Type : écran de consultation, recherche | US-005 : Enrichi | FNC-004 | Cahier des charges Démo (§3.3 p.7) |  |  |  |

## Hors MVP

| ID | Application | Module | EPIC | Profils | User Story | Objectif | Informations complémentaires | Écart | FNC | Source | Valeur (MoSCoW) | Effort (jours idéaux) | Priorité (1 à 5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EPIC-003 | Administration | Salles | Gérer les salles | Gestionnaire | • US-006 Gérer les salles | Tenir à jour l'offre de salles | Type : liste/filtre, écran de saisie, suppression |  | FNC-005 | Cahier des charges Démo (§4.1 p.9) |  |  |  |

## Valeurs à reporter

| FNC/US | Vérifié | Effort | Valeur | Priorité |
|---|---|---|---|---|
| US-003 |  | 3 | Must | 1 |
```

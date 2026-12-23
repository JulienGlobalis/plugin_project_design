# Short Fictional Product Backlog Example

Fictional project « Démo » (room reservations for associations). It shows
the layout and the rules, never facts to reuse. The first block is the
inventory 2.1 the backlog derives from; the second is the backlog, with its
EPIC table and its User Stories table.

## Inventory 2.1 of the Functional Design

```markdown
### 2.1 Produits, modules et fonctionnalités

| Application | Module | Fonctionnalités |
| --- | --- | --- |
| Réservations | Demandes | • [US-001](#31-us-001--déposer-une-demande) — Déposer une demande<br>• [US-002](#32-us-002--consulter-ses-demandes) — Consulter ses demandes<br>• [US-003](#33-us-003--annuler-une-demande) — Annuler une demande |
| Réservations | Salles | • [US-004](#34-us-004--consulter-le-planning) — Consulter le planning |
| Administration | Salles | • [US-005](#35-us-005--gérer-les-salles) — Gérer les salles |
```

## Backlog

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
| Conception fonctionnelle — Démo | Comportement détaillé des user stories | Aucune version transmise |
| Cahier des charges Démo | Besoin initial de la fédération | 02/09/2026 |
| Compte rendu de l'atelier du 12/09/2026 | Arbitrages sur les annulations | 12/09/2026 |

**Versions successives**

| Version | Date de livraison | Commentaire |
|---|---|---|

Géré par `product-backlog` depuis le 20/10/2026. Le tableau des EPIC
regroupe les user stories de la conception fonctionnelle ; le tableau des
user stories les détaille. Les colonnes Valeur, Effort et Priorité
sont remplies par l'utilisateur.

**Paramètres**

| Paramètre | Valeur |
|---|---|
| Gestion | Géré par `product-backlog` depuis le 20/10/2026 |
| Repère de synchronisation | Historique de la conception fonctionnelle, ligne du 18/10/2026 (US-003, Ajout) |
| Périmètre | MVP et Hors MVP |
| Colonnes | Colonnes par défaut |
| Colonnes masquables au rendu | Source |
| Échelles | Effort : jours idéaux ; Valeur : MoSCoW ; Priorité : 1 à 5 |
| Ordre des profils | Responsable associatif, Gestionnaire |
| Publics cibles | Associations : Responsable associatif ; Fédération : Gestionnaire |

## EPIC

| ID | Application | Module | EPIC | Description | User Stories | Source | Valeur (MoSCoW) | Effort (jours idéaux) | Priorité (1 à 5) | Périmètre |
|---|---|---|---|---|---|---|---|---|---|---|
| EPIC-001 | Réservations | Demandes | Gérer les demandes de réservation | • Dépôt d'une demande<br>• Suivi des demandes<br>• Annulation | • US-001 Déposer une demande<br>• US-002 Consulter ses demandes<br>• US-003 Annuler une demande | • Cahier des charges Démo (§3.1-3.2 p.5-6)<br>• Compte rendu de l'atelier du 12/09/2026 (00:14:20) | Must | 8 | 1 | MVP |
| EPIC-002 | Réservations | Salles | Consulter les salles | • Planning des salles<br>• Recherche d'un créneau libre | • US-004 Consulter le planning | • Cahier des charges Démo (§3.3 p.7) |  |  |  | MVP |
| EPIC-003 | Administration | Salles | Gérer le référentiel des salles | • Salles et équipements | • US-005 Gérer les salles | • Cahier des charges Démo (§4.1 p.9) |  |  |  | Hors MVP |

## User Stories

| ID | EPIC | User Story | Critère d'acceptation | Informations complémentaires | Source | Valeur (MoSCoW) | Effort (jours idéaux) | Priorité (1 à 5) | Périmètre |
|---|---|---|---|---|---|---|---|---|---|
| US-001 | EPIC-001 Gérer les demandes de réservation | En tant que Responsable associatif, je peux déposer une demande dans l'objectif de réserver une salle pour une activité | • La demande complète est enregistrée avec un état consultable<br>• Une demande incomplète n'est pas transmise | Type : écran de saisie<br>• Règles : RG-US-001-01 salle et date obligatoires | • Conception fonctionnelle (§3.1)<br>• Cahier des charges Démo (§3.1 p.5) | Must | 3 | 1 | MVP |
| US-002 | EPIC-001 Gérer les demandes de réservation | En tant que Responsable associatif, je peux consulter ses demandes dans l'objectif de suivre l'avancement de ses réservations | • La liste affiche les demandes du responsable avec leur état | Type : liste/filtre, écran de consultation | • Conception fonctionnelle (§3.2)<br>• Cahier des charges Démo (§3.2 p.6) |  |  |  | MVP |
| US-003 | EPIC-001 Gérer les demandes de réservation | En tant que Responsable associatif, je peux annuler une demande dans l'objectif de libérer la salle | • Une demande est annulable jusqu'à 48 heures avant le créneau | Type : changement de statut, envoi de courriel<br>• Règles : RG-US-003-01 annulation jusqu'à 48 h avant | • Conception fonctionnelle (§3.3)<br>• Compte rendu de l'atelier du 12/09/2026 (00:14:20) |  |  |  | MVP |
| US-004 | EPIC-002 Consulter les salles | En tant qu'utilisateur (tous profils), je peux consulter le planning dans l'objectif de ***\<A VALIDER\>*** | ***\<A VALIDER\>*** | Type : écran de consultation, recherche | • Conception fonctionnelle (§3.4)<br>• Cahier des charges Démo (§3.3 p.7) |  |  |  | MVP |
| US-005 | EPIC-003 Gérer le référentiel des salles | En tant que Gestionnaire, je peux gérer les salles dans l'objectif de tenir à jour l'offre de salles | • Une salle archivée n'est plus proposée à la réservation | Type : liste/filtre, écran de saisie, suppression | • Conception fonctionnelle (§3.5)<br>• Cahier des charges Démo (§4.1 p.9) |  |  |  | Hors MVP |

## Valeurs à reporter

| ID | Effort | Valeur | Priorité |
|---|---|---|---|
```

No value is waiting to be placed, so « Valeurs à reporter » is empty. The delivery message gives the
totals of the user's Effort values: EPIC-001, 8 days typed at EPIC level,
and 3 days on its user stories, shown side by side, never added.

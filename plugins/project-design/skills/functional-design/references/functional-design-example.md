# Short Fictional Functional Design Example

This example illustrates the document header, structure, granularity, stable
identifiers, and cross-references. It is not a template, Golden Output, fixture result, or
source of reusable project facts.

# Conception fonctionnelle — Démo

| Propriété | Valeur |
|---|---|
| Titre | Conception fonctionnelle |
| Sous-titre | Démo |
| Version | Aucune version transmise |
| Date de la version | Aucune version transmise |

**Documents de référence**

| Document | Description du document | Date |
|---|---|---|
| Project Canvas — Démo (version 1.0) | Cadrage validé du projet : contexte, objectifs, périmètre fonctionnel et questions. | 10/03/2026 |
| Cahier des charges de l'outil de réservation des salles | Besoins, périmètre et contraintes de l'outil exprimés par le centre. | 15/01/2026 |

**Versions successives**

| Version | Date de livraison | Commentaire |
|---|---|---|

## Contrôles de l'artefact

- Canvas de référence : Project Canvas Démo, version 1.0 ; figé le
  10/03/2026.
- Product Backlog : `product-backlog.md`, synchronisé avec l'inventaire 2.1.
- Mode de rédaction : étape par étape — étape en cours : 3. Spécifications
  fonctionnelles détaillées, par module — rédigés : Demandes.
- Statut de revue : brouillon de travail.
- Points en attente : aucun.

### Historique des modifications

| Date | ID concernés | Type de changement | Motif ou source | Statut de décision |
| --- | --- | --- | --- | --- |
| À définir | US-001, MSG-001, MSG-002 | Création | Conception fonctionnelle initiale à partir du Canvas fourni | Brouillon de travail |

## 1. Utilisateurs et droits

| ID acteur | Acteur ou rôle | Responsabilités | Interactions principales | Droits ou limites connus | Statut |
| --- | --- | --- | --- | --- | --- |
| ACT-001 | Responsable associatif | Déposer une demande et consulter son état | US-001 | À définir | Validé |
| ACT-002 | Agent d'accueil | Examiner et accepter ou refuser une demande | US-001 | À définir | Validé |

## 2. Spécifications générales

### 2.1 Produits, modules et fonctionnalités

La liste détaillée des fonctionnalités, leur périmètre (MVP ou hors MVP), leur effort, leur valeur et leur priorité figurent dans le Product Backlog (`product-backlog.md`), qui sert de base au découpage du projet.

| Application | Module | Fonctionnalités |
| --- | --- | --- |
| Réservations | Demandes | • [US-001](#31-us-001--déposer-une-demande) — Déposer une demande |

### 2.2 Processus globaux

#### PRC-001 — Traiter une demande de réservation

- **Déclencheur et objectif :** un responsable associatif souhaite réserver
  une salle.
- **Acteurs :** ACT-001, ACT-002
- **Étapes :**
  1. Dépôt de la demande.
  2. Examen de la demande.
  3. Décision.
  4. Consultation de l'état.
- **Résultat :** la demande possède un état consultable.
- **Fonctionnalités :** US-001
- **Variantes et points ouverts :** le mode d'approbation doit être décidé.

### 2.3 Règles de gestion globales

À définir.

## 3. Spécifications fonctionnelles détaillées

### 3.1 US-001 — Déposer une demande

#### Informations générales

| Propriété | Valeur |
| --- | --- |
| Identifiant | US-001 |
| Nom | Déposer une demande |
| Produit / module | Réservations / Demandes |
| EPIC | Gérer les demandes de réservation |
| Objectif | Permettre à ACT-001 de transmettre une demande de réservation |
| Acteurs cibles | ACT-001 |
| Maturité fonctionnelle | À confirmer |
| Prérequis | Le responsable associatif accède au service |
| Dépendances | Le mode d'approbation reste à décider |
| Traçabilité | Project Canvas — Démo (version 1.0), EPIC « Gérer les demandes de réservation » ; Cahier des charges de l'outil de réservation des salles (§4.2 p.9) |

#### Maquettes

À définir.

#### Actions possibles

- Saisir une demande de réservation.
- Transmettre la demande.

#### Règles d'accès

| Action | Profils autorisés | Condition |
| --- | --- | --- |
| Saisir une demande de réservation | ACT-001 | Aucune |
| Transmettre la demande | ACT-001 | Toutes les informations obligatoires sont renseignées |

#### Règles de gestion

| ID | Règle | Champ ou action concerné | Moment | Source |
| --- | --- | --- | --- | --- |
| RG-US-001-01 | La salle et la date souhaitée sont obligatoires | Salle demandée, date souhaitée | À la validation | Cahier des charges de l'outil de réservation des salles (§4.2 p.9) |
| RG-US-001-02 | Une demande ne porte que sur un créneau libre | Date souhaitée | À la validation | Cahier des charges de l'outil de réservation des salles (§4.2 p.9) |

#### Déclencheurs

| Événement | Envoi | Destinataires | Message |
| --- | --- | --- | --- |
| Demande transmise | Courriel | ACT-002 | MSG-002 |

#### Traitements planifiés

Aucun.

#### Cas d'usage

1. ACT-001 ouvre la saisie d'une demande.
2. Le service demande les informations de réservation.
3. ACT-001 renseigne les informations obligatoires et transmet la demande.
4. Le service enregistre la demande et confirme sa prise en compte.

| ID | Condition | Traitement | Retour visible | Message |
| --- | --- | --- | --- | --- |
| ERR-US-001-01 | Une information obligatoire manque | La transmission est refusée | L'information à compléter est identifiée | MSG-001 |

#### Critères d'acceptation

- **AC-US-001-01** — Lorsque toutes les informations obligatoires sont
  valides, la demande est enregistrée et un état consultable lui est associé.
- **AC-US-001-02** — Lorsqu'une information obligatoire manque, la demande
  n'est pas transmise et l'information concernée est identifiée.

#### Questions et décisions

- Quel mode d'approbation doit s'appliquer après le dépôt ?

## 4. Annexes

### 4.1 Catalogue global des messages

| ID message | Nom | Canal | Déclencheur | Destinataire ou public | Contenu fonctionnel ou formulation exacte approuvée | Informations dynamiques | Conditions | Statut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MSG-001 | Information obligatoire manquante | Information à l'écran | Transmission incomplète | ACT-001 | Indiquer l'information à compléter ; formulation exacte à définir | Libellé de l'information | Au moins une information obligatoire manque | À définir |
| MSG-002 | Nouvelle demande à examiner | Courriel | Demande transmise | ACT-002 | Informer l'agent d'accueil qu'une demande attend son examen ; formulation exacte à définir | Salle, date souhaitée, demandeur | Aucune | À définir |

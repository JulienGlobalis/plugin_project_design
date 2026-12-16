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
| À définir | FNC-001, MSG-001 | Création | Conception fonctionnelle initiale à partir du Canvas fourni | Brouillon de travail |

## 1. Utilisateurs et droits

| ID acteur | Acteur ou rôle | Responsabilités | Interactions principales | Droits ou limites connus | Statut |
| --- | --- | --- | --- | --- | --- |
| ACT-001 | Responsable associatif | Déposer une demande et consulter son état | FNC-001 | À définir | Validé |
| ACT-002 | Agent d'accueil | Examiner et accepter ou refuser une demande | FNC-001 | À définir | Validé |

## 2. Spécifications générales

### 2.1 Produits, modules et fonctionnalités

La liste détaillée des fonctionnalités, leur périmètre (MVP ou hors MVP), leur effort, leur valeur et leur priorité figurent dans le Product Backlog (`product-backlog.md`), qui sert de base au découpage du projet.

| Application | Module | Fonctionnalités |
| --- | --- | --- |
| Réservations | Demandes | • [FNC-001](#31-fnc-001--déposer-une-demande) — Déposer une demande |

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
- **Fonctionnalités :** FNC-001
- **Variantes et points ouverts :** le mode d'approbation doit être décidé.

### 2.3 Règles de gestion globales

À définir.

## 3. Spécifications fonctionnelles détaillées

### 3.1 FNC-001 — Déposer une demande

#### Informations générales

| Propriété | Valeur |
| --- | --- |
| Identifiant | FNC-001 |
| Nom | Déposer une demande |
| Produit / module | Réservations / Demandes |
| Maturité fonctionnelle | À confirmer |
| Objectif | Permettre à ACT-001 de transmettre une demande de réservation |
| Acteurs cibles | ACT-001 |
| Prérequis | Le responsable associatif accède au service |
| Postconditions | La demande est enregistrée avec un état consultable |
| Dépendances | Le mode d'approbation reste à décider |
| Règles globales applicables | À définir |
| Traçabilité | Project Canvas — Démo (version 1.0), périmètre fonctionnel et question d'approbation ; Cahier des charges de l'outil de réservation des salles (§4.2 p.9) |

#### Scénario nominal

1. ACT-001 ouvre la saisie d'une demande.
2. Le service demande les informations de réservation.
3. ACT-001 renseigne les informations obligatoires et transmet la demande.
4. Le service enregistre la demande et confirme sa prise en compte.

#### Scénarios alternatifs valides

À définir.

#### Erreurs et exceptions

| ID cas | Déclencheur ou condition | Traitement attendu | État résultant | Retour visible | Message lié |
| --- | --- | --- | --- | --- | --- |
| ERR-FNC-001-01 | Une information obligatoire manque | La transmission est refusée et le champ concerné est signalé | La demande n'est pas transmise | Le champ concerné est identifié | MSG-001 |

#### Critères d'acceptation

- **AC-FNC-001-01** — Lorsque toutes les informations obligatoires sont
  valides, la demande est enregistrée et un état consultable lui est associé.
- **AC-FNC-001-02** — Lorsqu'une information obligatoire manque, la demande
  n'est pas transmise et l'information concernée est identifiée.

#### Questions et décisions nécessaires

- Quel mode d'approbation doit s'appliquer après le dépôt ?
- Quelles informations de réservation sont obligatoires ?

#### Interfaces et champs

##### UI-001 — Formulaire de demande

| ID champ | Libellé ou information | Valeur ou format attendu | Obligatoire | Modifiable | Visibilité | Valeur par défaut ou source | Validation et comportement | Règles | Messages |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FLD-001 | Salle demandée | Salle existante | À définir | Oui | ACT-001 | Aucune | Une valeur doit être fournie avant transmission | À définir | MSG-001 |
| FLD-002 | Date souhaitée | Date de réservation | À définir | Oui | ACT-001 | Aucune | Les règles de disponibilité restent à définir | À définir | MSG-001 |

#### Règles de gestion propres à la fonctionnalité

À définir.

#### Messages

| ID message | Déclencheur | Canal | Destinataire ou public | Objet |
| --- | --- | --- | --- | --- |
| MSG-001 | Une information obligatoire manque | Information à l'écran | ACT-001 | Identifier l'information à compléter |

## 4. Annexes

### 4.1 Catalogue global des messages

| ID message | Nom | Canal | Déclencheur | Destinataire ou public | Contenu fonctionnel ou formulation exacte approuvée | Informations dynamiques | Conditions | Statut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MSG-001 | Information obligatoire manquante | Information à l'écran | Transmission incomplète | ACT-001 | Indiquer l'information à compléter ; formulation exacte à définir | Libellé de l'information | Au moins une information obligatoire manque | À définir |

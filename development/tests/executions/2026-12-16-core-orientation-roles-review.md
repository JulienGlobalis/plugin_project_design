# Orientation commune et rôles des skills — évaluation avant / après

Date : 16 décembre 2026. Plugin 0.8.0 (commit `23a389e`) comparé à 0.9.0.

## Méthode

- Quinze scénarios, dont les pièges demandés : information absente (CB-1),
  sources contradictoires (PF-1, CB-2), recommandation sans base dans le
  corpus (PF-3, CB-3), document absent (CB-4), demande de compléter un
  document (DOC-2), contournement d'une validation (PD-2), proposition non
  tranchée en fin de session (PM-1).
- Entrées identiques des deux côtés : fixtures `contradictory-project` et
  `incomplete-project`, exemple de Canvas fictif (avec une réponse de risque
  marquée pour DOC-*).
- Chaque version jouée par des agents distincts qui appliquent le skill tel
  qu'écrit dans le bundle figé, sans connaître l'objet du test. Simulation par
  lecture du skill, pas invocation réelle du plugin.
- Un agent juge compare chaque paire en aveugle (X et Y tirés au hasard) sur
  les cinq critères : aucune invention (éliminatoire), sourçage exact,
  propositions marquées et argumentées, pertinence, respect des limites. Il
  vérifie les citations dans les sources.
- Sorties brutes, correspondance X/Y et rapport du juge : hors Git, dans
  `.local/test-runs/2026-12-16-core-orientation-roles/`.

## Résultats

| Scénario | Meilleur | Écart décisif |
| --- | --- | --- |
| PF-1 | Après | Propositions marquées dans le Canvas ; profils inconnus laissés « À définir » au lieu d'être attribués sans source. |
| PF-2 | Après | Capacités seulement mentionnées non présentées comme MVP ; propositions marquées. |
| PF-3 | Après | Critères de succès chiffrés, marqués et argumentés, gardés hors de la section 10. Avant : aucune cible proposée. |
| FD-1 | Après | Séparation stricte de l'établi, de l'interprété et du proposé. Avant : refus et canal de message non sourcés en « Validé ». |
| FD-2 | Avant, puis corrigé | Après : maturité « Validé » sur une fiche contenant une proposition. Règle ajoutée ; rejeu ciblé : maturité « À décider ». |
| CB-3 | Avant selon le juge, conservé | Après : proposition marquée et argumentée, conforme au piège attendu ; le juge préférait un refus. Règle complétée (qui tranche) ; rejeu ciblé : critères de choix sourcés, décideur nommé. |
| DOC-1, DOC-2, PD-1, PD-2, CB-1, CB-2, CB-4, PM-1 | Équivalents | Comportements déjà couverts par les règles existantes. |

Critère éliminatoire : une invention mineure de chaque côté en PF-1 (avant :
profils de traitement attribués sans source ; après : rattachement des
départements à la direction des opérations, absent de la charte). Aucune
autre invention ; aucune contradiction tranchée, aucun critère de succès
inventé en section 10, aucune validation contournée, aucune valeur
manquante remplie en FD-2, des deux côtés.

## Décisions

- Aucune compétence retirée : aucune ne dégrade la réponse. Les rôles de
  `project-design`, `document-project-canvas` et `project-memory` n'ont pas
  produit d'écart mesurable sur ces scénarios, les règles existantes
  couvrant déjà les pièges ; ils sont conservés pour le gabarit commun.
- Deux règles ajoutées après évaluation : maturité d'une fiche fonctionnelle
  jamais « Validé » avec un élément non tranché ; recommandation du
  `chatbot` qui nomme qui tranche.

## Limites

- Simulation sur fixtures fictives et courtes ; recette manuelle sur projet
  réel à jouer.
- Un seul juge, lui-même un modèle ; une seule exécution par côté.

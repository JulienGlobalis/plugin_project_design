# Product Backlog et sa restitution — plan d'implémentation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implémenter les skills `product-backlog` (méthodologie 0.1) et `document-product-backlog` (0.1), avec un script de vérification, puis livrer le plugin en 0.12.0.

**Architecture:** Deux skills Markdown-first. L'artefact `_project-design/product-backlog.md` fait foi ; la restitution utilise les outils natifs de la plateforme. Un script stdlib `backlog_check.py` vérifie l'artefact (Markdown) et les rendus (`.xlsx`, `.docx`) ; les tests de contrat vérifient les règles écrites.

**Tech Stack:** Markdown, Python 3 bibliothèque standard (`zipfile`, `xml.etree`), `unittest`.

**Spec:** `development/documentation/specs/2026-12-18-product-backlog-design.md`, plus la demande utilisateur collée le 2026-12-18 (§ 1 à 8), dont le design reprend les décisions.

## Global Constraints

- Pas de commit, push ni tag : l'utilisateur gère Git ; proposer un message de commit à la fin, sans ligne Co-Authored-By.
- Orientation commune en tête de chaque `SKILL.md` (ligne `> Core orientation: …`), puis `## Role` (10 à 20 lignes, gabarit `Act as` / `**Mission:**` / `**Competences:**` / `**Posture:**` / `**Limits:**`, sans `FORECAST`).
- Libellé de proposition constant : « Proposition (sans source projet) : ».
- Cartouche : contrat `shared/document-header/README.md` 0.3 ; références `Document | Description du document | Date`, aucune abréviation, différences `Élément | V<N-1> | V<N>` en gras en Markdown, rouge `#C00000` (Word, Docs) ou texte enrichi rouge (Sheets, Excel).
- Le Canvas n'est jamais modifié, jamais cité comme source ni comme document de référence par `product-backlog`.
- Colonnes Vérifié, Effort, Valeur, Priorité : jamais écrites par un skill.
- Jamais de cellule fusionnée, jamais de tri par priorité.
- Renumérotation (FNC, EPIC, US) : proposée avec table ancien → nouveau, appliquée seulement après validation de l'utilisateur.
- Tableur produit seulement sur demande ; reprise des valeurs d'un tableur seulement sur demande, par `product-backlog`.
- Scripts : `python3 -I`, stdlib, aucun chemin absolu ni nom d'utilisateur écrit, aucun accès à `~/.claude/` ni `~/.codex/`.
- Aucun contenu du projet client de référence dans le plugin ; exemples fictifs.
- Ne pas changer les quatre fixtures permanentes ni les Golden Outputs.

## Review Focus

- Reprise d'un fichier amorcé dont des lignes Hors MVP portent des valeurs alors que l'utilisateur choisit « MVP seul » : les valeurs doivent apparaître dans « Valeurs à reporter », sinon perte signalée (Task 1, `test_lost_user_value_is_reported`).
- Cellules contenant `\|`, `<br>` ou des puces : le parseur ne doit pas décaler les colonnes (Task 1, `test_escaped_pipe_keeps_column_count`).
- Échelle en tailles T-shirt : aucun total attendu, aucun faux défaut (Task 1, `test_tshirt_scale_has_no_total`).
- Fonctionnalité retirée dans l'inventaire 2.1 (« (retirée) ») : ne doit pas être exigée dans le backlog (Task 1, `test_withdrawn_feature_is_not_required`).
- Cartouche d'un tableur en texte enrichi (`<r>` dans les chaînes partagées) : les fragments doivent être concaténés avant comparaison (Task 2, `test_rich_text_cartouche_matches`).

---

### Task 1: `backlog_check.py`, mode Markdown

**Files:**
- Create: `plugins/project-design/skills/project-design/scripts/backlog_check.py`
- Create: `development/tests/tools/test_backlog_check.py`
- Modify: `development/tests/tools/test_isolated_mode.py` (ajouter `backlog_check.py` à la liste `--help`)

**Interfaces:**
- Produces:
  - `@dataclass(frozen=True) class Issue: code: str; location: str; message: str`
  - `@dataclass class Table: section: str; header: list[str]; rows: list[list[str]]; line: int`
  - `parse_tables(text: str) -> list[Table]` (section = dernier titre `##` rencontré ; `\|` n'est pas un séparateur)
  - `parse_header(text: str) -> dict` : `{"title", "subtitle", "version", "date", "references": list[list[str]], "versions": list[list[str]]}`
  - `check_markdown(backlog: str, functional_design: str | None = None, previous: str | None = None) -> list[Issue]`
  - CLI : `backlog_check.py markdown <backlog.md> [--functional-design F] [--previous P]` ; sortie JSON `{"status": "ok"|"issues", "issues": [...]}` ; code 0 si ok, 1 si défauts, 2 si erreur d'usage.
- Codes d'`Issue` (exacts) : `column-count`, `duplicate-id`, `missing-fnc`, `unknown-fnc`, `story-without-fnc`, `canvas-cited`, `total-mismatch`, `user-value-lost`, `references-format`.

- [ ] **Step 1: Write the failing tests** — fichiers Markdown construits dans le test (backlog minimal valide en orientation US et en orientation EPIC, inventaire 2.1 minimal) :
  - `test_valid_backlog_has_no_issue` : `check_markdown(valid_us, fd)` → `[]` ; idem `valid_epic`.
  - `test_row_with_wrong_column_count` → un `Issue("column-count", …)`.
  - `test_duplicate_us_id` (deux `US-003`, dont une en puce d'orientation EPIC) → `duplicate-id`.
  - `test_fnc_of_inventory_missing_from_backlog` → `missing-fnc` ; `test_fnc_unknown_to_inventory` → `unknown-fnc`.
  - `test_story_without_fnc` (cellule FNC vide) → `story-without-fnc`.
  - `test_source_citing_the_canvas` (Source « Project Canvas, § 5.2 ») → `canvas-cited`.
  - `test_epic_table_total_mismatch` (Total Nb d'éléments 7 pour 3 + 3) → `total-mismatch` ; même chose pour l'effort en jours idéaux.
  - `test_tshirt_scale_has_no_total` : Effort (taille T-shirt), sans ligne Total → `[]`.
  - `test_lost_user_value_is_reported` : `previous` avec `FNC-004` Effort `3`, nouveau backlog sans cette valeur ni ligne dans « Valeurs à reporter » → `user-value-lost` ; avec la ligne dans « Valeurs à reporter » → `[]`.
  - `test_changed_user_value_is_reported` : Valeur `M` devenue `L` → `user-value-lost`.
  - `test_withdrawn_feature_is_not_required` : `FNC-009 Exporter (retirée)` dans 2.1, absente du backlog → `[]`.
  - `test_escaped_pipe_keeps_column_count` : cellule `a \| b<br>• c` → `[]`.
  - `test_old_reference_format_is_reported` : références `Document | Date` → `references-format`.
  - `test_cli_exit_codes` : `subprocess` en `-I`, 0 sur valide, 1 sur défaut, 2 sur fichier absent.

- [ ] **Step 2: Run tests to verify they fail**

Run: `python3 -m unittest development/tests/tools/test_backlog_check.py -v`
Expected: FAIL (`ModuleNotFoundError: backlog_check`).

- [ ] **Step 3: Implement** `backlog_check.py` avec les signatures ci-dessus. Règles fixées :
  - Colonnes reconnues par libellé, l'échelle entre parenthèses ignorée (`Effort (jours idéaux)` → `Effort`) ; colonnes utilisateur : `Vérifié`, `Effort`, `Valeur`, `Priorité`.
  - Identifiants : `EPIC-\d{3}`, `US-\d{3}`, `FNC-\d{3}` ; en orientation EPIC, les `US-nnn` sont lus dans les puces de la colonne `User Story`.
  - Inventaire 2.1 : FNC lus dans le tableau de la section dont le titre commence par `### 2.1` ; une puce contenant « (retirée) » ou « (withdrawn) » est ignorée.
  - Valeurs utilisateur comparées par clé `ID` ; si l'ID n'existe plus, par `FNC` (première ligne qui porte ce FNC) ; une valeur est conservée si elle figure dans le tableau de la section `## Valeurs à reporter` (`FNC/US | Vérifié | Effort | Valeur | Priorité`).
  - Totaux : vérifiés seulement si toutes les valeurs de la colonne sont des nombres (virgule décimale acceptée).
  - `canvas-cited` : cellule Source contenant « Canvas » (insensible à la casse).
  - Import local du dossier du script comme les autres scripts (`SCRIPT_DIRECTORY` dans `sys.path`), sans écriture de fichier.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python3 -m unittest development/tests/tools/test_backlog_check.py development/tests/tools/test_isolated_mode.py development/tests/tools/test_memory_guard.py -v`
Expected: PASS.

### Task 2: `backlog_check.py`, modes `xlsx` et `docx`

**Files:**
- Modify: `plugins/project-design/skills/project-design/scripts/backlog_check.py`
- Modify: `development/tests/tools/test_backlog_check.py`

**Interfaces:**
- Consumes: `Issue`, `parse_header`, `check_markdown` (Task 1) ; `source_convert.Package` pour ouvrir l'OOXML (refus des DTD déjà intégré).
- Produces:
  - `expected_file_name(header: dict, extension: str) -> str` → `f"{title} – {subtitle} – v{version}.{extension}"` (tiret demi-cadratin U+2013 entouré d'espaces).
  - `check_xlsx(path: Path, backlog: str) -> list[Issue]`
  - `check_docx(path: Path, backlog: str) -> list[Issue]`
  - CLI : `backlog_check.py xlsx <fichier.xlsx> --backlog <backlog.md>` et `backlog_check.py docx <fichier.docx> --backlog <backlog.md>`.
- Codes : `merged-cells`, `cartouche-not-first`, `header-row-not-frozen`, `header-row-not-filtered`, `cartouche-mismatch`, `file-name`, `client-view-leak`, `red-outside-change`, `total-not-formula`, `sources-page-missing`.

- [ ] **Step 1: Write the failing tests** — classeurs et documents OOXML minimaux écrits par le test avec `zipfile` (fonction d'aide `make_xlsx(sheets: dict[str, str], shared: list[str])`) :
  - `test_valid_workbook_has_no_issue` : onglets `Cartouche`, `Backlog détaillé`, `Par EPIC`, `Version client`, ligne 1 figée (`<pane ySplit="1" state="frozen"/>`), `<autoFilter>`, totaux en `<f>SUM(…)</f>` → `[]`.
  - `test_merged_cell_anywhere` (y compris dans `Cartouche`) → `merged-cells`.
  - `test_cartouche_not_first` → `cartouche-not-first`.
  - `test_view_without_frozen_row` → `header-row-not-frozen` ; sans `autoFilter` → `header-row-not-filtered`.
  - `test_rich_text_cartouche_matches` : titre en deux fragments `<r>` → `[]` ; version différente du Markdown → `cartouche-mismatch`.
  - `test_wrong_file_name` → `file-name` ; nom attendu `Product Backlog – Démo – v1.0.xlsx` pour titre `Product Backlog`, sous-titre `Démo`, version `1.0`.
  - `test_client_view_with_internal_id` (cellule `US-004` ou `Proposition (sans source projet) :` dans `Version client`) → `client-view-leak`.
  - `test_red_outside_last_column_of_differences` : onglet `Différences V1.0 – V2.0`, rouge `FFC00000` dans la colonne `V1.0` → `red-outside-change`.
  - `test_total_typed_as_number` (ligne `Total` sans `<f>`) → `total-not-formula`.
  - `test_docx_merged_cell` (`w:gridSpan` ou `w:vMerge`) → `merged-cells` ; `test_docx_without_sources_page` → `sources-page-missing`.

- [ ] **Step 2: Run tests to verify they fail**

Run: `python3 -m unittest development/tests/tools/test_backlog_check.py -v`
Expected: FAIL sur les nouveaux tests (`AttributeError: check_xlsx`).

- [ ] **Step 3: Implement** `expected_file_name`, `check_xlsx`, `check_docx`. Onglets lus via `xl/workbook.xml` et ses relations, dans l'ordre du classeur ; onglets de vue = tous sauf `Cartouche` et ceux qui commencent par `Différences` ; vue client = onglet dont le nom contient « client » ; rouge = police `FFC00000` (style de cellule ou fragment `<rPr><color rgb>`), autorisé seulement dans la dernière colonne des onglets `Différences`. Le Cartouche doit contenir titre, sous-titre, version, date et chaque ligne des tableaux de références et de versions du Markdown.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python3 -m unittest development/tests/tools/test_backlog_check.py -v`
Expected: PASS.

### Task 3: skill `product-backlog` 0.1

**Files:**
- Modify: `plugins/project-design/skills/product-backlog/SKILL.md` (réécriture complète, frontmatter `description` compris)
- Create: `plugins/project-design/skills/product-backlog/references/backlog-structure.md`
- Create: `plugins/project-design/skills/product-backlog/references/backlog-method.md`
- Create: `plugins/project-design/skills/product-backlog/references/quality-checklist.md`
- Create: `plugins/project-design/skills/product-backlog/references/product-backlog-example.md`
- Create: `development/tests/tools/test_product_backlog_contract.py`
- Modify: `development/tests/tools/test_core_orientation_contract.py`, `test_memory_rules_contract.py`, `test_document_header_contract.py` (retirer `product-backlog` des placeholders ; l'ajouter à `READING_SKILLS` et à la liste « Never write the memory yourself »)

**Interfaces:**
- Consumes: CLI `backlog_check.py markdown` (Task 1).
- Produces: libellés exacts réutilisés par Task 4 et Task 6 : sections `## MVP`, `## Hors MVP`, `## Estimation par EPIC`, `## Valeurs à reporter` ; tableau `**Paramètres**` ; marqueur de préambule « Géré par `product-backlog` depuis le <date> » ; paramètre « Repère de synchronisation ».

- [ ] **Step 1: Write the failing contract test** `test_product_backlog_contract.py` :
  - `SKILL.md` : frontmatter `name: product-backlog`, description sans « placeholder » ; sections `## Role`, `## Status` (« methodology 0.1 »), `## Creation Questions`, `## Takeover of the Seeded File`, `## Synchronization With functional-design`, `## Estimation`, `## Project Memory`, `## Boundaries`, `## References` ; liens vers les quatre références et vers `shared/document-header/README.md`.
  - Les sept questions de création, dans l'ordre : orientation, colonnes, périmètre, échelles, vues de restitution, titre et sous-titre, expression de besoin initiale et marquage des écarts.
  - `backlog-structure.md` contient exactement la ligne de colonnes par défaut `| ID | Application | Module | EPIC | Profils | User Story | Objectif | Informations complémentaires | Écart | FNC | Source | Valeur | Effort | Priorité |` et l'en-tête `| Module | EPIC | Nb d'éléments | Effort (<échelle>) | Story points proposés | Justification | Hypothèses / commentaire |`.
  - `backlog-method.md` contient la liste fermée des 16 types d'implémentation dans l'ordre de la demande (`navigation`, `liste/filtre`, `écran de consultation`, `écran de saisie`, `action sur une sélection`, `changement de statut`, `suppression`, `import`, `export`, `génération de document`, `envoi de courriel`, `notification dans l'application`, `traitement automatique planifié ou déclenché`, `tableau de bord`, `recherche`, `reprise de données`), l'ordre dans une EPIC, `1, 2, 3, 5, 8, 13, 20`.
  - Phrases de garde-fou présentes (texte aplati) : « never writes, changes, or clears a value in Vérifié, Effort, Valeur, or Priorité », « Never merge cells », « Never reorder rows by priority », « never modifies the Project Canvas and never cites it », « only after the user validates the old → new table », « Valeurs à reporter », « Import of spreadsheet values ».
  - L'exemple passe `check_markdown(example, example_fd)` sans défaut, avec `example_fd` = `skills/functional-design/references/functional-design-example.md` si ses FNC correspondent, sinon un inventaire 2.1 inclus dans l'exemple (l'exemple doit alors porter sa propre section « Inventaire 2.1 utilisé »).

- [ ] **Step 2: Run to verify it fails**

Run: `python3 -m unittest development/tests/tools/test_product_backlog_contract.py development/tests/tools/test_core_orientation_contract.py -v`
Expected: FAIL.

- [ ] **Step 3: Write `SKILL.md` and the four references** à partir du design (sections Artefact, Questions, Méthode, Reprise, Restitution) et des § 1 à 6 de la demande. Contenu fixé :
  - Rôle : product owner ; limites : pas de conception fonctionnelle (ajout ou retrait de fonctionnalité → `functional-design`), pas de mise en forme (→ `document-product-backlog`), pas de sprint ni release.
  - Questions de création en un bloc, recommandation argumentée pour chacune ; échelles reprises du fichier amorcé ; réponses écrites dans **Paramètres**, jamais redemandées ; changement d'orientation sur demande sans perte.
  - Reprise : accord préalable ; conversion vers la configuration choisie ; valeurs sur la première US d'une FNC découpée, lignes signalées ; « Valeurs à reporter » ; cartouche converti à la mise à jour suivante sans nouvelle version ; ancien cartouche `Document | Date` converti en `Document | Description du document | Date`.
  - Reprise des valeurs d'un tableur (sur demande, seulement si un tableur a été produit) : lecture de la feuille, liste des différences sur Vérifié, Effort, Valeur, Priorité, écriture des seules valeurs acceptées.
  - Synchronisation : resynchronisation depuis 2.1 et l'historique du Functional Design postérieur au repère ; `product-backlog` possède le périmètre ; demande d'ajout ou de retrait de fonctionnalité renvoyée à `functional-design`.
  - Version propre au backlog, question en deux temps du contrat 0.3 ; tableau de différences à chaque nouvelle version.
  - Estimation : story points proposés au niveau EPIC, élément de référence demandé à la première proposition ; totaux sur valeurs numériques de l'utilisateur ; charge avec ses coefficients ; arbitrages argumentés hors enveloppe.
  - Vérification : lancer `python3 -I <plugin>/skills/project-design/scripts/backlog_check.py markdown _project-design/product-backlog.md --functional-design _project-design/functional-design.md --previous <version précédente lue>` et corriger avant livraison.
  - Mémoire du projet : section identique à celle de `document-project-canvas`, avec « Never write the memory yourself ».
  - Exemple fictif (projet « Démo » du Canvas d'exemple, ou nouveau projet fictif), orientation US et extrait en orientation EPIC.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python3 -m unittest discover -s development/tests/tools -p 'test_*.py'`
Expected: PASS (aucun test existant cassé).

### Task 4: skill `document-product-backlog` 0.1

**Files:**
- Modify: `plugins/project-design/skills/document-product-backlog/SKILL.md` (réécriture, description comprise)
- Create: `plugins/project-design/skills/document-product-backlog/references/document-structure.md`
- Create: `plugins/project-design/skills/document-product-backlog/references/format-guidance.md`
- Create: `plugins/project-design/skills/document-product-backlog/references/quality-checklist.md`
- Create: `development/tests/tools/test_document_product_backlog_contract.py`
- Modify: les trois tests de placeholders (retirer `document-product-backlog`, l'ajouter aux lecteurs de mémoire)

**Interfaces:**
- Consumes: libellés de Task 3 ; CLI `backlog_check.py xlsx|docx` (Task 2) ; `expected_file_name`.

- [ ] **Step 1: Write the failing contract test** :
  - `SKILL.md` : structure calquée sur `document-project-canvas` (Workflow en sept étapes, `## Project Memory`, `## Boundaries`, `## References`), description sans « placeholder ».
  - Trois vues nommées « Détaillée », « Par EPIC », « Version client » ; cinq formats ; phrases : « onglet « Cartouche » », « ligne 1 figée et filtrable », « aucune cellule fusionnée », « `<Titre> – <Sous-titre> – v<M.m>` », « mis à jour sur place », « produced only on request », « hand over to `product-backlog`» pour les valeurs saisies, « return to `product-backlog`» pour un cartouche absent, `#C00000`.
  - Version client : « no internal ID, internal source, or unvalidated proposal », « Public cible », lignes écartées listées dans le message de livraison.

- [ ] **Step 2: Run to verify it fails** — `python3 -m unittest development/tests/tools/test_document_product_backlog_contract.py -v` → FAIL.

- [ ] **Step 3: Write `SKILL.md` and the three references** à partir du § 6 (rendus) et du § 7 de la demande. Contenu fixé : Google Sheets via le connecteur Google Sheets (gel `frozenRowCount: 1`, `setBasicFilter`, formules `SUM`, `textFormatRuns` pour le rouge) seulement si ce format a été choisi ; Excel et Word avec les outils natifs de la plateforme ; vérification par `backlog_check.py xlsx|docx` et relecture ; aucune modification de contenu, incohérence renvoyée à `product-backlog`.

- [ ] **Step 4: Run tests** — `python3 -m unittest discover -s development/tests/tools -p 'test_*.py'` → PASS.

### Task 5: `functional-design` 0.13 et contrats partagés

**Files:**
- Modify: `plugins/project-design/skills/functional-design/SKILL.md` (Status 0.13, Boundaries, paragraphe sur le backlog)
- Modify: `plugins/project-design/skills/functional-design/references/product-backlog.md` (section `## After Takeover by product-backlog`)
- Modify: `plugins/project-design/skills/functional-design/references/quality-checklist.md`
- Modify: `plugins/project-design/shared/core-orientation/README.md` (0.2, ligne `product-backlog`)
- Modify: `plugins/project-design/shared/quality-rules/README.md` (`documents/` : `.xlsx` nommé selon le contrat 0.3)
- Modify: `plugins/project-design/skills/project-design/SKILL.md:103` et `scripts/workflow.py:265` si le texte présente encore `product-backlog` comme placeholder
- Test: `development/tests/tools/test_functional_design_contract.py`, `test_core_orientation_contract.py`

- [ ] **Step 1: Write the failing tests** :
  - FD : « functional-design methodology 0.13 » ; texte aplati contenant « Once `product-backlog` manages the backlog (marker « Géré par `product-backlog` »), never write `_project-design/product-backlog.md` » et « propose a renumbering with an old → new table and apply it only after the user validates it ».
  - Orientation : ligne de tableau commençant par `| product-backlog |` mentionnant `Objectif` et `Story points proposés`.

- [ ] **Step 2: Run to verify failure** — `python3 -m unittest development/tests/tools/test_functional_design_contract.py development/tests/tools/test_core_orientation_contract.py -v` → FAIL.

- [ ] **Step 3: Edit the files.** FD garde sa question de gel du Canvas et l'amorçage du backlog ; après reprise, il écrit seulement 2.1 et l'historique, puis propose de lancer `product-backlog`.

- [ ] **Step 4: Run all tests** → PASS.

### Task 6: version 0.12.0 et documentation

**Files:**
- Modify: `plugins/project-design/.claude-plugin/plugin.json` (`0.12.0`), `.codex-plugin/plugin.json` (`0.12.0+codex.<AAAAMMJJhhmmss>`), `skills/project-design/scripts/plugin_version.py` (`PLUGIN_VERSION = "0.12.0"`)
- Modify: `CHANGELOG.md`, `README.md` (tableaux EN et FR, notices des deux skills avec prompts exécutables), `plugins/project-design/README.md`, `development/documentation/USER_GUIDE.md`, `development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md`, `development/PROJECT_CONTEXT.md`
- Create: `development/tests/manual/product-backlog.md` ; Modify: `development/tests/manual/document-product-backlog.md`, `development/tests/manual/README.md`

- [ ] **Step 1: Update versions and docs**; recettes manuelles avec les cas du § 8 de la demande.
- [ ] **Step 2: Run** `python3 -m unittest discover -s development/tests/tools -p 'test_*.py'` → PASS ; `claude plugin validate plugins/project-design` → passé ; `quick_validate.py` sur les onze skills → valides ; recherche des mentions « placeholder » restantes pour les deux skills → aucune.

### Task 7: rejeu fictif et vérification des rendus

**Files:** sorties sous `.local/test-runs/2026-12-18-product-backlog/` (hors Git), rapport `development/tests/executions/2026-12-18-product-backlog-review.md`.

- [ ] **Step 1:** Construire un projet fictif (Canvas, Functional Design, backlog amorcé à l'ancien cartouche avec valeurs utilisateur, dont des lignes Hors MVP valorisées) et jouer les scénarios du § 8 avec les deux skills : orientation EPIC puis US, colonnes par défaut puis personnalisées, reprise, FNC découpée, élément absent du besoin initial, objectif sans source, trois vues en Excel, Word et Google Sheets, mise à jour d'une feuille avec efforts saisis, V2.0 après V1.0 avec tableau de différences.
- [ ] **Step 2:** `backlog_check.py` sur chaque Markdown, `.xlsx` et `.docx` → aucun défaut ; Google Sheet relue par le connecteur (aucune fusion, ligne 1 figée, filtre, rouge limité), puis supprimée du Drive.
- [ ] **Step 3:** Rapport CI (passé, échoué, non applicable) et message de commit proposé.

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository converts Universal Dependencies (UD) trees into the Cambridge Grammar of the English Language (CGEL) syntactic formalism. The project includes both gold-annotated data and rule-based conversion tools.

## Key Commands

### Testing and Validation
```bash
# Run all tests with pytest
python -m pytest

# Validate specific CGEL tree files (default: datasets/ewt.cgel and datasets/twitter.cgel)
python validate_trees.py

# Validate specific files
python validate_trees.py datasets/ewt.cgel datasets/twitter.cgel
```

### Evaluation
```bash
# Compare gold vs predicted CGEL trees
# Usage: python eval.py <gold_file> <pred_file>
python eval.py datasets/ewt.cgel datasets/twitter.cgel
```

### Conversion
```bash
# Convert UD trees to CGEL format using rule-based system
# This uses the DepEdit configuration in convertor/ud-to-cgel.ini
python ud_to_cgel.py
```

### Web Interface for Testing
```bash
# Run Flask app for interactive UD-to-CGEL conversion
cd convertor
python app.py
# Then visit http://localhost:5000 to test English text → UD → CGEL conversion
```

### Dataset Operations
```bash
# Parse LaTeX forest-package trees into machine-readable format
python parse_forest.py

# Parse older LaTeX parsetree-package trees
python parse.py
```

## Core Architecture

### Tree Representation (cgel.py)

The `Node` class represents tree nodes with:
- `constituent`: Syntactic category (e.g., 'N', 'VP', 'Clause')
- `deprel`: Dependency relation/function (e.g., 'Head', 'Subj', 'Obj', 'Mod')
- `text`: Terminal token text
- `label`: Coindexation label for gaps and antecedents
- `head`: Parent node reference

The `Tree` class provides:
- `trees(file, check_format=False)`: Iterator for parsing CGEL tree files
- `tree.validate()`: Comprehensive validation of tree structure and annotation conventions
- `tree.sentence(gaps=True)`: Reconstruct sentence text from tree
- `tree.draw()`: Pretty-print tree in PENMAN-like notation

CGEL trees use PENMAN-style notation with special features:
- `:deprel (Constituent :t "text")` for nodes
- Labels for coindexation: `x / Constituent` defines label, then reference `x` elsewhere
- Gaps marked with lowercase single-letter constituents or explicit `GAP` nodes

### Projection System (constituent.py)

Defines how lexical categories project to phrasal categories:
- N → Nom → NP → Clause
- V → VP → Clause
- Adj → AdjP
- Adv → AdvP
- D → DP → NP
- P → PP

The `level` dictionary maps (function, head_category) pairs to the appropriate projection level.

### UD-to-CGEL Conversion (ud_to_cgel.py)

Rule-based conversion pipeline:
1. Load UD trees from CoNLL-U format
2. Apply DepEdit rules from `convertor/ud-to-cgel.ini`
3. Project categories using the constituent system
4. Generate CGEL trees with proper head-dependent structure

The conversion handles:
- Clause type enrichment (clausetype.py)
- Category projection for lexical items
- Function assignment based on UD relations
- Tree restructuring for CGEL-specific constructions

### Validation System (validate_trees.py, Tree.validate())

The validation system checks:
- Category name format (must match `^[A-Z]([A-Za-z_]*)(\+[A-Z][A-Za-z_]*)*(-Coordination)?$`)
- Head count (exactly one Head per constituent, except special cases)
- Valid parent-child combinations (e.g., N must be :Head of Nom)
- Projection consistency (lexical categories properly project phrases)
- VP layer structure (internal complements not unnecessarily split)
- Coindexation in relative clauses and gaps
- Fused relative clause structure
- Clause vs. Clause_rel placement rules

Returns warning count; asserts on fatal errors.

### Dataset Structure

**Gold data:**
- `datasets/ewt.cgel` + `datasets/ewt_ud.conllu`: UD gold from EWT with manual CGEL annotation
- `datasets/twitter.cgel` + `datasets/twitter_ud.conllu`: CGEL gold with corresponding UD trees

**Input trees:**
- `trees/`: LaTeX forest/parsetree format trees (original annotation format)

**Conversions:**
- `conversions/`: Outputs and logs from UD-to-CGEL conversion

### Evaluation (eval.py)

Computes tree edit distance between gold and predicted CGEL trees:
- Uses Levenshtein distance on span sequences
- Considers both constituency (categories) and functions (deprels)
- Reports precision, recall, tree accuracy, and normalized edit distance
- Groups spans by (left, right) bounds and compares depth-ordered category/function sequences

## Development Notes

- Tree files use UTF-8 encoding with PENMAN-like notation
- Each tree has metadata headers starting with `# ` (sent_id, sent_num, text, sent)
- The `check_format=True` parameter ensures round-trip consistency (parse → draw → parse)
- Coindexation uses labels like `x / NP` to mark antecedents and `x` to reference gaps
- The validation system is strict - all assertions must pass for well-formed trees
- When adding new tree validation rules, update the `Tree.validate()` method in cgel.py

## Dependencies

Install with: `pip install -r requirements.txt`

Key packages:
- `conllu`: Parse CoNLL-U format UD trees
- `pylatexenc`: Handle LaTeX-encoded Unicode in trees
- `levenshtein`: Compute edit distance for evaluation
- `tqdm`: Progress bars for batch processing
- `stanza` (for web interface): Automatic UD parsing of English text
- `depedit`: Rule-based tree transformation for UD-to-CGEL conversion
- `flask` (for web interface): Local testing server

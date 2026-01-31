# Architecture SOP — Selenium Java → Playwright Converter

## Purpose
Provide deterministic, auditable steps for parsing, transforming, and emitting Playwright JS/TS code from Selenium Java TestNG projects.

## High-level Flow
1. Ingest: Accept Java source files via UI (paste/upload) into a temporary workspace (`.tmp/input`).
2. Parse: Use a Java parser to produce an AST for each `.java` file.
3. Analyze: Identify test classes, TestNG annotations, PageObjects, and utility classes.
4. Transform: Apply mapping rules to convert AST nodes to Playwright-equivalent constructs (tests, fixtures, locators, assertions).
5. Emit: Generate TypeScript files under `output/` preserving mapping metadata and source-to-target traceability.
6. Report: Produce a mapping report indicating `mapped` vs `manual-review-required` files.

## Files and Directories
- `.tmp/` — ephemeral workspace for parsing and intermediate artifacts.
- `output/` — final generated Playwright project (must be separate from source).
- `architecture/` — SOPs, mapping rules, and decision logs.
- `tools/` — deterministic scripts: parsers, transformers, emitters.

## Error Handling
- All tools must exit non-zero on unrecoverable errors and write structured logs to `.tmp/logs`.
- Ambiguous constructs must be included in the mapping report, not silently skipped.

## Security
- Never execute input Java code. Only static analysis and AST transformations are allowed.

## Testing
- Unit tests for parser and transformer must be provided under `tools/tests` using pytest or Node test runner depending on implementation language.


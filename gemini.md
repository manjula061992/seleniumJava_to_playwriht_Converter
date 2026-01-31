# gemini.md — Project Constitution

## Project
Name: Selenium-to-Playwright Converter (Java Selenium -> Playwright JS/TS)
Owner: System Pilot
Created: 2026-01-31

## Purpose
Define immutable project rules, the data schemas for inputs/outputs, behavioral invariants, and the decision gate for when code may be generated.

## Data Schemas

### Input Schema (Selenium Java Project Representation)
JSON shape describing the source project that the converter will consume.

{
  "projectRoot": "string",                  // filesystem root path
  "pomXml": "string | null",               // pom.xml contents or null
  "srcFiles": [                              // array of source file descriptors
    {
      "path": "string",                    // relative path
      "language": "java",                  // source language
      "content": "string"                  // full file text
    }
  ],
  "testFramework": "TestNG|JUnit|None",
  "pageObjectsPattern": {
    "enabled": "boolean",
    "package": "string"
  }
}

### Output Schema (Playwright JS/TS Project Representation)

{
  "projectRoot": "string",
  "packageJson": "string",
  "playwrightConfig": "string",
  "srcFiles": [
    {
      "path": "string",
      "language": "js|ts",
      "content": "string"
    }
  ],
  "testsMapped": [
    {
      "sourceFile": "string",
      "targetFile": "string",
      "status": "mapped|manual-review-required"
    }
  ]
}

## Behavioral Rules (Immutable)
- Never modify source files in-place; output must be written to a separate `output/` folder.
- Maintain one-to-one traceability mapping between source and generated files.
- Preserve test semantics where deterministically translatable; flag ambiguous constructs for manual review.
- Use TypeScript by default unless user requests JavaScript.
- Do not attempt runtime execution or network calls during conversion (static transformation only).

### Project Confirmation from User
- Target: Convert TestNG Selenium Java projects supplied via UI into Playwright JS/TS.
- Delivery: Emit converted project to an `output/` directory and render preview in the UI for download.
- Priority: Convert everything; prioritize readability of generated code over strict 1:1 structural mapping. Flag ambiguous or non-deterministic constructs for manual review.

## Architectural Invariants
- Converter runs in three phases: Parse -> Transform -> Emit.
- All transformations must produce an AST-backed intermediate representation.
- Every emitted file must include a header block indicating original source path and transformation metadata.

## Gate for Coding
Coding of conversion tools begins only after:
- Discovery questions in `task_plan.md` are answered
- Input/Output JSON schema is confirmed by the user

-- Coding Gate Update --
Discovery answers received and recorded in `task_plan.md`. Proceed to Phase 1 (confirm schemas and design AST mapping rules). Ensure `gemini.md` schemas remain authoritative; update only when schema changes are approved.


# findings.md

## Initial Findings
- Project intent: Selenium Java -> Playwright JS/TS conversion.
- Existing BLAST doc mandates data-first approach and halting until discovery questions answered.

## Known Constraints
- User prefers enterprise-level outputs and deterministic mappings.
- Conversion requires parsing Java source and TestNG constructs.

## Open Questions
- Input source retrieval method (local path vs Git URL).
- Target language preference (JS vs TS).

## Answers Received
- Input source will be provided by the user via the UI (paste/upload).
- Default output: TypeScript, with option to emit JavaScript.

## Implications
- UI must support file upload or paste of Java source and display converted output.
- Converter should produce TypeScript by default and include a switch for JavaScript output.


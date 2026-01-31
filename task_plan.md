# task_plan.md — Blueprint

## Objective
Convert enterprise Selenium Java (Maven, TestNG) projects into Playwright (JS/TS) projects while preserving test semantics and Page Object patterns.

## Phases
1. Phase 0: Initialization (completed by creating memory files and halting for discovery)
2. Phase 1: Discovery & Data Schema confirmation
3. Phase 2: Connectivity & Tooling verification (Node, Playwright installation checks)
4. Phase 3: Architect & Design transformation rules (AST mapping rules)
5. Phase 4: Implement conversion tools (parse, transform, emit)
6. Phase 5: Stylize & QA (formatting, linting, sample run)
7. Phase 6: Trigger (CI integration, publish to registry or repo)

## Discovery Questions (Answer before coding)
- North Star: What is the singular desired outcome?
- Integrations: Which external services (Slack, GitHub, CI/CD) must be integrated? Are tokens available?
- Source of Truth: Where will we fetch source projects from (local path, Git repo URL, zip)?
- Delivery Payload: Should the converted project be pushed to a new Git repo, returned as a zip, or saved locally to `output/`?
- Behavioral Rules: Any additional rules or constraints (e.g., prefer TS, maintain exact test names, map TestNG annotations to Playwright hooks)?

## Checklists
- [ ] Confirm Data Schema in `gemini.md`
- [ ] Provide sample Selenium Java project for mapping
- [ ] Decide TS vs JS output
- [ ] Approve scope for automated mapping vs manual-review items

## Acceptance Criteria
- Conversion emits a runnable Playwright project matching the sample's test semantics for at least 3 representative tests.
- Mapping report with per-file status is generated.

## Discovery Answers (User)

- **North Star:** Convert Selenium Java (TestNG) tests into Playwright JS/TS using an automated converter.
- **Integrations:** Focused conversion of TestNG Selenium Java tests into Playwright JS/TS; no external services required at this stage.
- **Source of Truth:** The user will paste or upload Selenium Java code via the UI; conversion operates on that provided input.
- **Delivery Payload:** Emit converted project into a new `output/` directory and present results in the UI for download/preview.
- **Behavioral Rules:** Convert everything; prioritize readability over strict 1:1 mapping; default to TypeScript but allow JavaScript; preserve test semantics and provide manual-review flags for ambiguous constructs.

## Next Steps

1. Confirm the Input/Output JSON schemas in `gemini.md` (update if needed).
2. Decide default target language (TypeScript by default; allow JS toggle in UI).
3. Design AST-based mapping rules for common TestNG patterns, PageObjects, and WebDriver usages.
4. Implement a minimal UI prototype to accept Java source and display converted output into `output/`.
5. Create the initial parser/transform/emitter scaffolding and run a sample conversion.


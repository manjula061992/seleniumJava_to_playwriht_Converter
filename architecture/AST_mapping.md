# AST Mapping Rules — High Level

## TestNG to Playwright
- `@BeforeTest` / `@BeforeClass` -> `test.beforeAll` or `test.describe` setup (choose based on scope)
- `@BeforeMethod` / `@Before` -> `test.beforeEach`
- `@AfterMethod` / `@After` -> `test.afterEach`
- `@Test` -> `test()` block; preserve `priority`, `groups` in a `metadata` comment
- Assertion mappings:
  - `Assert.assertEquals(a,b)` -> `expect(a).toBe(b)`
  - `Assert.assertTrue(cond)` -> `expect(cond).toBeTruthy()`
  - `Assert.assertFalse(cond)` -> `expect(cond).toBeFalsy()`

## Page Object Model
- Java PageFactory `@FindBy(xpath = "...")` -> Playwright `page.locator('xpath=...')` or `page.locator('//...')` (prefer readable locator helper functions)
- Methods that perform actions (click, sendKeys) -> async functions returning void; use `await page.click()` / `await page.fill()`

## WebDriver -> Playwright
- `driver.get(url)` -> `await page.goto(url)`
- `element.sendKeys()` -> `await locator.fill()`
- `element.click()` -> `await locator.click()`
- Wait strategies: replace implicit waits and sleeps with `await page.waitForSelector()` and Playwright's auto-waiting API

## Non-deterministic Constructs
- Reflection, dynamic locators, and custom waits -> mark as `manual-review-required` and emit a TODO comment in generated file

## File Header Metadata
Each emitted file must include a header with:
- Original source path
- Mapping status
- Timestamp


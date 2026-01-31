# Converter usage

Prerequisites:
- Python 3.8+ installed
- Install Python dependency: `pip install -r tools/requirements.txt`

Run conversion:

```bash
python tools/convert.py path/to/SampleTest.java --out-dir output --lang ts
```

Output:
- Generated TypeScript files will be in `output/` with names like `Class_converted.ts` or `Class_po.ts`.
- A mapping report `SampleTest.mapping.json` will be written to `output/`.

Notes:
- This is a first-pass AST-based transformer. It handles detection of classes, methods, TestNG `@Test` annotations, and `@FindBy(xpath="...")` locators.
- Complex method body translations are marked TODO and require iterative enhancement.

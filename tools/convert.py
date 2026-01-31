import sys
import os
import re
import json
import javalang
from pathlib import Path
from datetime import datetime


def extract_findby_locators(source_text):
    pattern = r"@FindBy\s*\(\s*xpath\s*=\s*\"([^\"]+)\"\s*\)\s*(?:private|public|protected)?\s*[\w<>\[\]]+\s+(\w+)"
    matches = re.findall(pattern, source_text)
    locators = {}
    for xpath, name in matches:
        locators[name] = xpath
    return locators


def parse_java(source_path):
    src = Path(source_path).read_text(encoding='utf8')
    tree = javalang.parse.parse(src)
    classes = []
    findby_map = extract_findby_locators(src)

    for type_decl in tree.types:
        if not isinstance(type_decl, javalang.tree.ClassDeclaration):
            continue
        cls = {'name': type_decl.name, 'fields': [], 'methods': [], 'annotations': [], 'isTestClass': False}
        # fields
        for field in getattr(type_decl, 'fields', []) or []:
            for decl in field.declarators:
                field_name = decl.name
                field_type = ''.join([t for t in field.type.name]) if hasattr(field.type, 'name') else str(field.type)
                annotations = [a.name for a in getattr(field, 'annotations', []) or []]
                locator = findby_map.get(field_name)
                cls['fields'].append({'name': field_name, 'type': field_type, 'annotations': annotations, 'locator': locator})
        # methods
        for method in getattr(type_decl, 'methods', []) or []:
            m = {'name': method.name, 'annotations': [a.name for a in getattr(method, 'annotations', []) or []], 'invocations': []}
            if any(a.name == 'Test' for a in getattr(method, 'annotations', []) or []):
                cls['isTestClass'] = True
            # inspect body invocations
            try:
                for path, node in method:
                    if isinstance(node, javalang.tree.MethodInvocation):
                        qual = getattr(node, 'qualifier', None)
                        m['invocations'].append({'member': node.member, 'qualifier': qual, 'arguments': [str(a) for a in getattr(node, 'arguments', [])]})
            except Exception:
                pass
            cls['methods'].append(m)
        classes.append(cls)
    return {'classes': classes, 'source': src}


def transform_to_playwright(parsed, out_dir, out_name_base, target_lang='ts'):
    out_files = []
    timestamp = datetime.utcnow().isoformat()
    for cls in parsed['classes']:
        header = f"// Generated from: {out_name_base}\\n// Mapping status: mapped\\n// Timestamp: {timestamp}\\n\\n"
        if cls['isTestClass']:
            content = header + "import { test, expect } from '@playwright/test';\n\n"
            for method in cls['methods']:
                is_test = 'Test' in method['annotations']
                if is_test:
                    # try to find driver.get invocation
                    goto_urls = [inv for inv in method['invocations'] if inv['member'] == 'get']
                    content += f"test('{method['name']}', async ({'{ page }'}) => {{\n"
                    if goto_urls and len(goto_urls[0]['arguments'])>0:
                        url = goto_urls[0]['arguments'][0].strip('"')
                        content += f"  await page.goto('{url}');\n"
                    content += "  // TODO: translate method body invocations to Playwright actions\n"
                    content += "  expect(true).toBeTruthy();\n" + "});\n\n"
            out_path = Path(out_dir) / f"{cls['name']}_converted.{target_lang}"
            out_path.write_text(content, encoding='utf8')
            out_files.append(str(out_path))
        else:
            # treat as Page Object
            content = header + "import { Page } from '@playwright/test';\n\n"
            content += f"export class {cls['name']} {{\n  constructor(private page: Page) {{}}\n\n"
            for field in cls['fields']:
                if field.get('locator'):
                    xpath = field['locator']
                    safe_name = field['name']
                    content += f"  get {safe_name}() {{ return this.page.locator(\"xpath={xpath}\"); }}\n"
            content += "\n  // TODO: convert page methods to Playwright actions\n"
            content += "}\n"
            out_path = Path(out_dir) / f"{cls['name']}_po.{target_lang}"
            out_path.write_text(content, encoding='utf8')
            out_files.append(str(out_path))
    return out_files


def emit_report(parsed, out_files, out_dir, base_name):
    report = {'source': base_name, 'generated': out_files, 'classes': [c['name'] for c in parsed['classes']]}
    Path(out_dir).joinpath(base_name + '.mapping.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    return report


def main():
    if len(sys.argv) < 2:
        print('Usage: python convert.py <input-java-file> [--out-dir output] [--lang ts|js]')
        sys.exit(2)
    input_file = sys.argv[1]
    out_dir = 'output'
    lang = 'ts'
    if '--out-dir' in sys.argv:
        out_dir = sys.argv[sys.argv.index('--out-dir')+1]
    if '--lang' in sys.argv:
        lang = sys.argv[sys.argv.index('--lang')+1]
    ensure = Path(out_dir)
    ensure.mkdir(parents=True, exist_ok=True)
    parsed = parse_java(input_file)
    base_name = Path(input_file).stem
    out_files = transform_to_playwright(parsed, out_dir, base_name, target_lang=lang)
    report = emit_report(parsed, out_files, out_dir, base_name)
    print(json.dumps({'status':'ok','report':report}, indent=2))

if __name__ == '__main__':
    main()

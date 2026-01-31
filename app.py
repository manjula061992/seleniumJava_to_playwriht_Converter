import os
import sys
import json
import re
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify, send_file

try:
    import javalang
    JAVALANG_AVAILABLE = True
except ImportError:
    JAVALANG_AVAILABLE = False

app = Flask(__name__)
OUTPUT_DIR = Path(__file__).parent / 'output'
OUTPUT_DIR.mkdir(exist_ok=True)


def extract_findby_locators(source_text):
    pattern = r'@FindBy\s*\(\s*xpath\s*=\s*"([^"]+)"\s*\)\s*(?:private|public|protected)?\s*[\w<>\[\]]+\s+(\w+)'
    matches = re.findall(pattern, source_text)
    locators = {}
    for xpath, name in matches:
        locators[name] = xpath
    return locators


def parse_java(source_text):
    if not JAVALANG_AVAILABLE:
        return {'classes': [], 'source': source_text, 'error': 'javalang not installed'}
    
    try:
        tree = javalang.parse.parse(source_text)
    except Exception as e:
        return {'classes': [], 'source': source_text, 'error': str(e)}
    
    classes = []
    findby_map = extract_findby_locators(source_text)

    for type_decl in tree.types:
        if not isinstance(type_decl, javalang.tree.ClassDeclaration):
            continue
        
        cls = {
            'name': type_decl.name,
            'fields': [],
            'methods': [],
            'annotations': [a.name for a in getattr(type_decl, 'annotations', []) or []],
            'isTestClass': False
        }
        
        # Extract fields
        for field in getattr(type_decl, 'fields', []) or []:
            for decl in field.declarators:
                field_name = decl.name
                field_type = str(field.type)
                annotations = [a.name for a in getattr(field, 'annotations', []) or []]
                locator = findby_map.get(field_name)
                cls['fields'].append({
                    'name': field_name,
                    'type': field_type,
                    'annotations': annotations,
                    'locator': locator
                })
        
        # Extract methods
        for method in getattr(type_decl, 'methods', []) or []:
            m = {
                'name': method.name,
                'annotations': [a.name for a in getattr(method, 'annotations', []) or []],
                'invocations': []
            }
            
            if any(a.name == 'Test' for a in getattr(method, 'annotations', []) or []):
                cls['isTestClass'] = True
            
            cls['methods'].append(m)
        
        classes.append(cls)
    
    return {'classes': classes, 'source': source_text}


def transform_to_playwright(parsed, timestamp, lang='ts'):
    output_files = []
    ts = datetime.utcnow().isoformat()
    
    for cls in parsed['classes']:
        header = f"// Generated from Java class: {cls['name']}\n// Timestamp: {ts}\n\n"
        
        if cls['isTestClass']:
            # Generate test file
            content = header + "import { test, expect } from '@playwright/test';\n\n"
            for method in cls['methods']:
                is_test = 'Test' in method['annotations']
                if is_test:
                    content += f"test('{method['name']}', async ({{ page }}) => {{\n"
                    content += "  // TODO: Add test implementation\n"
                    content += "  expect(true).toBeTruthy();\n"
                    content += "});\n\n"
            
            filename = f"{cls['name']}_test.{lang}"
            filepath = OUTPUT_DIR / filename
            filepath.write_text(content, encoding='utf8')
            output_files.append({'name': filename, 'path': str(filepath), 'type': 'test'})
        else:
            # Generate Page Object file
            content = header + "import { Page } from '@playwright/test';\n\n"
            content += f"export class {cls['name']} {{\n"
            content += "  constructor(private page: Page) {}\n\n"
            
            for field in cls['fields']:
                if field.get('locator'):
                    xpath = field['locator'].replace('"', '\\"')
                    content += f"  get {field['name']}() {{\n"
                    content += f"    return this.page.locator(\"xpath={xpath}\");\n"
                    content += "  }\n\n"
            
            content += "  // TODO: Add page methods\n"
            content += "}\n"
            
            filename = f"{cls['name']}_po.{lang}"
            filepath = OUTPUT_DIR / filename
            filepath.write_text(content, encoding='utf8')
            output_files.append({'name': filename, 'path': str(filepath), 'type': 'page-object'})
    
    return output_files


HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Selenium → Playwright Converter</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        h1 { color: #333; margin-bottom: 30px; text-align: center; }
        .row { display: flex; gap: 20px; margin-bottom: 20px; }
        .col { flex: 1; }
        textarea { width: 100%; height: 400px; padding: 12px; font-family: monospace; border: 1px solid #ddd; border-radius: 4px; font-size: 12px; }
        .controls { display: flex; gap: 10px; margin: 15px 0; }
        select, button { padding: 10px 20px; border: 1px solid #ddd; border-radius: 4px; cursor: pointer; font-size: 14px; }
        button { background: #007bff; color: white; border: none; }
        button:hover { background: #0056b3; }
        .output-section { background: white; padding: 20px; border-radius: 4px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        .output-section h3 { margin-bottom: 15px; color: #333; }
        pre { background: #f8f8f8; padding: 15px; border-radius: 4px; overflow-x: auto; border: 1px solid #ddd; max-height: 500px; overflow-y: auto; }
        .download-links { margin-top: 15px; }
        .download-links a { display: inline-block; margin: 5px 5px 5px 0; padding: 8px 15px; background: #28a745; color: white; text-decoration: none; border-radius: 4px; font-size: 12px; }
        .download-links a:hover { background: #218838; }
        .error { color: #d32f2f; background: #ffebee; padding: 12px; border-radius: 4px; margin: 10px 0; }
        .success { color: #388e3c; background: #e8f5e9; padding: 12px; border-radius: 4px; margin: 10px 0; }
        .loading { color: #ff9800; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Selenium Java → Playwright JS/TS Converter</h1>
        
        <div class="row">
            <div class="col output-section">
                <h3>Step 1: Paste Java Code</h3>
                <textarea id="source" placeholder="Paste your Selenium Java test code here..."></textarea>
                
                <div class="controls">
                    <select id="lang">
                        <option value="ts">TypeScript (.ts)</option>
                        <option value="js">JavaScript (.js)</option>
                    </select>
                    <button onclick="convertCode()">🔄 Convert</button>
                </div>
            </div>
            
            <div class="col output-section">
                <h3>Step 2: Download Converted Files</h3>
                <div id="status">Ready to convert. Paste Java code and click Convert.</div>
                <div id="downloadLinks" class="download-links"></div>
                <div id="output" style="margin-top: 15px;">
                    <h4>Preview:</h4>
                    <pre id="preview">No output yet</pre>
                </div>
            </div>
        </div>
    </div>

    <script>
        async function convertCode() {
            const source = document.getElementById('source').value;
            const lang = document.getElementById('lang').value;
            const statusDiv = document.getElementById('status');
            const linksDiv = document.getElementById('downloadLinks');
            const previewDiv = document.getElementById('preview');
            
            if (!source.trim()) {
                statusDiv.innerHTML = '<div class="error">Please paste Java code first</div>';
                return;
            }
            
            statusDiv.innerHTML = '<div class="loading">Converting...</div>';
            linksDiv.innerHTML = '';
            previewDiv.textContent = 'Converting...';
            
            try {
                const response = await fetch('/convert', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ source, lang })
                });
                
                if (!response.ok) {
                    const text = await response.text();
                    statusDiv.innerHTML = '<div class="error">Conversion failed: ' + text + '</div>';
                    return;
                }
                
                const data = await response.json();
                
                if (data.error) {
                    statusDiv.innerHTML = '<div class="error">Error: ' + data.error + '</div>';
                    previewDiv.textContent = data.error;
                    return;
                }
                
                if (data.files && data.files.length > 0) {
                    statusDiv.innerHTML = '<div class="success">✓ Conversion successful! ' + data.files.length + ' file(s) generated.</div>';
                    
                    previewDiv.textContent = data.files[0].content;
                    
                    data.files.forEach(f => {
                        const a = document.createElement('a');
                        a.href = '/download/' + f.name;
                        a.textContent = '⬇ ' + f.name;
                        a.download = f.name;
                        linksDiv.appendChild(a);
                    });
                } else {
                    statusDiv.innerHTML = '<div class="error">No files generated</div>';
                    previewDiv.textContent = 'No output generated';
                }
            } catch (e) {
                statusDiv.innerHTML = '<div class="error">Error: ' + e.message + '</div>';
                previewDiv.textContent = 'Error: ' + e.message;
            }
        }
    </script>
</body>
</html>
'''


@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/convert', methods=['POST'])
def convert():
    try:
        data = request.get_json()
        source = data.get('source', '')
        lang = data.get('lang', 'ts')
        
        if not source or not source.strip():
            return jsonify({'error': 'No Java source provided'}), 400
        
        timestamp = datetime.utcnow().timestamp()
        
        # Parse
        parsed = parse_java(source)
        if 'error' in parsed:
            return jsonify({'error': parsed['error']}), 400
        
        # Transform
        output_files = transform_to_playwright(parsed, timestamp, lang)
        
        if not output_files:
            return jsonify({'error': 'No classes found in Java code'}), 400
        
        # Read generated files and return
        files_data = []
        for f in output_files:
            with open(f['path'], 'r', encoding='utf8') as fp:
                files_data.append({
                    'name': f['name'],
                    'content': fp.read(),
                    'type': f['type']
                })
        
        return jsonify({'status': 'ok', 'files': files_data})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/download/<filename>')
def download(filename):
    try:
        file_path = OUTPUT_DIR / filename
        if not file_path.exists():
            return 'File not found', 404
        return send_file(str(file_path), as_attachment=True)
    except Exception as e:
        return str(e), 500


if __name__ == '__main__':
    print("=" * 60)
    print("Selenium → Playwright Converter UI")
    print("=" * 60)
    if not JAVALANG_AVAILABLE:
        print("⚠ WARNING: javalang not installed. Run: pip install javalang")
    print("✓ Starting server on http://localhost:5000")
    print("✓ Open http://localhost:5000 in your browser")
    print("=" * 60)
    app.run(debug=False, port=5000, host='127.0.0.1')

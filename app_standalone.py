import http.server
import socketserver
import json
import re
import urllib.parse
from pathlib import Path
from datetime import datetime
from urllib.parse import unquote

PORT = 5000
OUTPUT_DIR = Path(__file__).parent / 'output'
OUTPUT_DIR.mkdir(exist_ok=True)


def parse_java_simple(source_text):
    """Simple regex-based Java parser without external dependencies."""
    classes = []
    
    # Find all class declarations
    class_pattern = r'(?:public\s+)?class\s+(\w+)'
    class_matches = re.finditer(class_pattern, source_text)
    
    for match in class_matches:
        cls_name = match.group(1)
        cls_start = match.start()
        
        # Find class body (from {  to closing })
        cls_text = source_text[cls_start:]
        brace_count = 0
        cls_end = 0
        for i, char in enumerate(cls_text):
            if char == '{':
                brace_count += 1
            elif char == '}':
                brace_count -= 1
                if brace_count == 0:
                    cls_end = i
                    break
        
        cls_body = cls_text[:cls_end+1] if cls_end > 0 else cls_text
        
        # Find methods
        methods = []
        method_pattern = r'(?:@Test|@BeforeTest|@AfterTest|@BeforeMethod|@AfterMethod)?\s*(?:public|private)\s+(?:void|[\w<>]+)\s+(\w+)\s*\('
        for m in re.finditer(method_pattern, cls_body):
            method_name = m.group(1)
            methods.append({'name': method_name, 'annotations': []})
        
        # Find FindBy annotations
        fields = []
        findby_pattern = r'@FindBy\s*\(\s*xpath\s*=\s*"([^"]+)"\s*\)\s*(?:private|public)?\s*[\w<>\[\]]+\s+(\w+)'
        for m in re.finditer(findby_pattern, cls_body):
            xpath = m.group(1)
            field_name = m.group(2)
            fields.append({'name': field_name, 'locator': xpath, 'type': 'WebElement'})
        
        # Check if it's a test class
        is_test = '@Test' in cls_body or 'extends BaseTest' in cls_body
        
        classes.append({
            'name': cls_name,
            'fields': fields,
            'methods': methods,
            'isTestClass': is_test
        })
    
    return {'classes': classes, 'source': source_text}


def transform_to_playwright(parsed, lang='ts'):
    """Transform parsed Java to Playwright."""
    output_files = []
    ts = datetime.utcnow().isoformat()
    
    for cls in parsed['classes']:
        header = f"// Generated from Java class: {cls['name']}\n// Timestamp: {ts}\n\n"
        
        if cls['isTestClass']:
            # Test file
            content = header + "import { test, expect } from '@playwright/test';\n\n"
            for method in cls['methods']:
                content += f"test('{method['name']}', async ({{ page }}) => {{\n"
                content += "  // TODO: Add test implementation\n"
                content += "  expect(true).toBeTruthy();\n"
                content += "});\n\n"
            
            filename = f"{cls['name']}_test.{lang}"
            filepath = OUTPUT_DIR / filename
            filepath.write_text(content, encoding='utf8')
            output_files.append({'name': filename, 'content': content})
        else:
            # Page Object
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
            output_files.append({'name': filename, 'content': content})
    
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
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        h1 { color: white; margin-bottom: 30px; text-align: center; font-size: 28px; }
        .row { display: flex; gap: 20px; margin-bottom: 20px; flex-wrap: wrap; }
        .col { flex: 1; min-width: 350px; }
        textarea { width: 100%; height: 400px; padding: 12px; font-family: monospace; border: none; border-radius: 4px; font-size: 12px; resize: vertical; }
        .controls { display: flex; gap: 10px; margin: 15px 0; flex-wrap: wrap; }
        select, button { padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; font-size: 14px; font-weight: 500; }
        select { background: white; color: #333; }
        button { background: #28a745; color: white; }
        button:hover { background: #218838; }
        .output-section { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
        .output-section h3 { margin-bottom: 15px; color: #333; font-size: 16px; }
        pre { background: #f8f8f8; padding: 15px; border-radius: 4px; overflow-x: auto; border: 1px solid #ddd; max-height: 500px; overflow-y: auto; font-size: 11px; }
        .download-links { margin-top: 15px; }
        .download-links a { display: inline-block; margin: 5px 5px 5px 0; padding: 8px 15px; background: #007bff; color: white; text-decoration: none; border-radius: 4px; font-size: 12px; }
        .download-links a:hover { background: #0056b3; }
        .error { color: #d32f2f; background: #ffebee; padding: 12px; border-radius: 4px; margin: 10px 0; border-left: 4px solid #d32f2f; }
        .success { color: #388e3c; background: #e8f5e9; padding: 12px; border-radius: 4px; margin: 10px 0; border-left: 4px solid #388e3c; }
        .loading { color: #ff9800; font-weight: bold; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Selenium Java → Playwright Converter</h1>
        
        <div class="row">
            <div class="col">
                <div class="output-section">
                    <h3>📝 Paste Java Code</h3>
                    <textarea id="source" placeholder="Paste your Selenium Java test code here..."></textarea>
                    
                    <div class="controls">
                        <select id="lang">
                            <option value="ts">TypeScript (.ts)</option>
                            <option value="js">JavaScript (.js)</option>
                        </select>
                        <button onclick="convertCode()">🔄 Convert</button>
                    </div>
                </div>
            </div>
            
            <div class="col">
                <div class="output-section">
                    <h3>⬇ Download</h3>
                    <div id="status">Ready to convert. Paste Java code and click Convert.</div>
                    <div id="downloadLinks" class="download-links"></div>
                    
                    <h3 style="margin-top: 20px;">Preview</h3>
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
                statusDiv.innerHTML = '<div class="error">❌ Please paste Java code first</div>';
                return;
            }
            
            statusDiv.innerHTML = '<div class="loading">⏳ Converting...</div>';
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
                    statusDiv.innerHTML = '<div class="error">❌ Error: ' + text + '</div>';
                    return;
                }
                
                const data = await response.json();
                
                if (data.error) {
                    statusDiv.innerHTML = '<div class="error">❌ ' + data.error + '</div>';
                    return;
                }
                
                if (data.files && data.files.length > 0) {
                    statusDiv.innerHTML = '<div class="success">✅ Success! ' + data.files.length + ' file(s) generated.</div>';
                    
                    previewDiv.textContent = data.files[0].content;
                    
                    data.files.forEach(f => {
                        const a = document.createElement('a');
                        a.href = '/download?file=' + encodeURIComponent(f.name);
                        a.textContent = '⬇ ' + f.name;
                        linksDiv.appendChild(a);
                    });
                } else {
                    statusDiv.innerHTML = '<div class="error">❌ No files generated</div>';
                }
            } catch (e) {
                statusDiv.innerHTML = '<div class="error">❌ Error: ' + e.message + '</div>';
            }
        }
    </script>
</body>
</html>
'''


class ConverterHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode('utf-8'))
        elif self.path.startswith('/download'):
            filename = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get('file', [''])[0]
            if filename:
                filepath = OUTPUT_DIR / unquote(filename)
                if filepath.exists():
                    self.send_response(200)
                    self.send_header('Content-type', 'text/plain')
                    self.send_header('Content-Disposition', f'attachment; filename="{filename}"')
                    self.end_headers()
                    self.wfile.write(filepath.read_bytes())
                else:
                    self.send_response(404)
                    self.end_headers()
            else:
                self.send_response(400)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        if self.path == '/convert':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            try:
                data = json.loads(body.decode('utf-8'))
                source = data.get('source', '')
                lang = data.get('lang', 'ts')
                
                if not source or not source.strip():
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'error': 'No Java source provided'}).encode('utf-8'))
                    return
                
                # Parse and transform
                parsed = parse_java_simple(source)
                if not parsed['classes']:
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'error': 'No classes found in Java code'}).encode('utf-8'))
                    return
                
                output_files = transform_to_playwright(parsed, lang)
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'ok', 'files': output_files}).encode('utf-8'))
            
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()


if __name__ == '__main__':
    print("=" * 70)
    print("Selenium → Playwright Converter")
    print("=" * 70)
    print(f"✓ Starting on http://localhost:{PORT}")
    print("✓ Open http://localhost:5000 in your browser")
    print("=" * 70)
    
    with socketserver.TCPServer(("", PORT), ConverterHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n✓ Server stopped")

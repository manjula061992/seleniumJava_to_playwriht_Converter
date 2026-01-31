#!/usr/bin/env python3
"""
Standalone Selenium to Playwright Converter UI
Zero external dependencies - uses only Python stdlib
"""
import http.server
import socketserver
import json
import re
from urllib.parse import parse_qs, urlparse
from pathlib import Path

PORT = 5000
OUTPUT_DIR = Path(__file__).parent / 'output'
OUTPUT_DIR.mkdir(exist_ok=True)

HTML = '''<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Selenium to Playwright Converter</title>
<style>*{margin:0;padding:0;box-sizing:border-box}body{font-family:Arial,sans-serif;background:#f0f2f5;min-height:100vh;padding:20px}
.container{max-width:1400px;margin:0 auto}.header{text-align:center;margin-bottom:30px}h1{color:#333;font-size:28px;margin-bottom:10px}.desc{color:#666;font-size:14px}
.content{display:grid;grid-template-columns:1fr 1fr;gap:20px}@media(max-width:900px){.content{grid-template-columns:1fr}}
.card{background:white;border-radius:8px;padding:20px;box-shadow:0 2px 8px rgba(0,0,0,0.1)}
textarea{width:100%;height:400px;padding:12px;font-family:monospace;font-size:12px;border:1px solid #ddd;border-radius:4px;resize:vertical}
.controls{display:flex;gap:10px;margin:15px 0;flex-wrap:wrap}
select,button{padding:10px 16px;border:none;border-radius:4px;font-size:13px;cursor:pointer}
select{background:white;border:1px solid #ddd;color:#333}
button{background:#007bff;color:white;font-weight:bold}button:hover{background:#0056b3}
#status{padding:10px;border-radius:4px;margin:10px 0;font-size:13px;min-height:20px}
.success{background:#e8f5e9;color:#2e7d32;border-left:4px solid #4caf50}
.error{background:#ffebee;color:#c62828;border-left:4px solid #f44336}
.loading{background:#fff3e0;color:#e65100;border-left:4px solid #ff9800}
#preview{background:#f8f8f8;padding:12px;border:1px solid #ddd;border-radius:4px;max-height:450px;overflow:auto;font-size:11px;margin-top:10px}
.links{display:flex;flex-direction:column;gap:8px;margin-top:15px}
.links a{padding:10px;background:#28a745;color:white;text-decoration:none;border-radius:4px;text-align:center;font-weight:bold}
.links a:hover{background:#218838}
</style></head>
<body>
<div class="container">
<div class="header"><h1>🚀 Selenium Java → Playwright JS/TS Converter</h1><p class="desc">Convert your Selenium Java tests to Playwright automatically</p></div>
<div class="content">
<div class="card">
<h3>📝 Paste Java Code</h3>
<textarea id="source" placeholder="Paste your Selenium Java test code here...&#10;&#10;Example:&#10;@Test&#10;public void testLogin() {&#10;  driver.get(&quot;https://example.com&quot;);&#10;  element.sendKeys(&quot;username&quot;);&#10;}"></textarea>
<div class="controls">
<select id="lang"><option value="ts">📘 TypeScript (.ts)</option><option value="js">📙 JavaScript (.js)</option></select>
<button onclick="convert()">🔄 Convert</button>
</div>
</div>
<div class="card">
<h3>⬇️ Download & Preview</h3>
<div id="status">Ready. Paste Java code and click Convert.</div>
<div class="links" id="links"></div>
<h4 style="margin-top:20px">Preview Output</h4>
<pre id="preview">No output yet</pre>
</div>
</div>
</div>
<script>
function convert(){const src=document.getElementById('source').value,lang=document.getElementById('lang').value,status=document.getElementById('status'),links=document.getElementById('links'),preview=document.getElementById('preview');
if(!src.trim()){status.className='error';status.textContent='❌ No Java code provided';return}
status.className='loading';status.textContent='⏳ Converting...';links.innerHTML='';preview.textContent='Processing...';
fetch('/api/convert',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({source:src,lang:lang})})
.then(r=>r.json()).then(d=>{
if(d.error){status.className='error';status.textContent='❌ '+d.error;preview.textContent=d.error;return}
if(d.files&&d.files.length){status.className='success';status.textContent='✅ Success! '+d.files.length+' file(s) converted.';preview.textContent=d.files[0].content;
d.files.forEach(f=>{const a=document.createElement('a');a.href='/api/download?f='+encodeURIComponent(f.name);a.download=f.name;a.textContent='⬇️ '+f.name;links.appendChild(a)})
}else{status.className='error';status.textContent='❌ No output generated'}})
.catch(e=>{status.className='error';status.textContent='❌ Error: '+e.message;preview.textContent=e.message})}
</script></body></html>'''


def simple_java_parse(code):
    """Extract classes and methods from Java code using regex."""
    classes = []
    
    # Find class declarations
    for match in re.finditer(r'(?:public\s+)?class\s+(\w+)', code):
        cls_name = match.group(1)
        # Find methods
        methods = []
        for m in re.finditer(r'(?:public|private)\s+(?:void|[\w<>]+)\s+(\w+)\s*\(', code):
            methods.append({'name': m.group(1)})
        
        # Find @FindBy locators
        fields = []
        for f in re.finditer(r'@FindBy\s*\(\s*xpath\s*=\s*"([^"]+)"\s*\)\s*(?:private|public)?\s*[\w<>\[\]]+\s+(\w+)', code):
            fields.append({'name': f.group(2), 'locator': f.group(1)})
        
        is_test = '@Test' in code or 'extends BaseTest' in code
        classes.append({
            'name': cls_name,
            'methods': methods,
            'fields': fields,
            'isTestClass': is_test
        })
    
    return classes


def to_playwright(classes, lang='ts'):
    """Generate Playwright files."""
    files = []
    ext = lang
    
    for cls in classes:
        if cls['isTestClass']:
            content = f"// Generated from: {cls['name']}.java\n// Target: Playwright\n\n"
            content += "import { test, expect } from '@playwright/test';\n\n"
            for method in cls['methods']:
                content += f"test('{method['name']}', async ({{ page }}) => {{\n"
                content += "  // TODO: Implement test\n"
                content += "  expect(true).toBeTruthy();\n"
                content += "});\n\n"
            filename = f"{cls['name']}_test.{ext}"
        else:
            content = f"// Generated from: {cls['name']}.java\n// Page Object\n\n"
            content += "import { Page } from '@playwright/test';\n\n"
            content += f"export class {cls['name']} {{\n"
            content += "  constructor(private page: Page) {}\n\n"
            for field in cls['fields']:
                xpath = field['locator'].replace('"', '\\"')
                content += f"  get {field['name']}() {{\n"
                content += f"    return this.page.locator(\"xpath={xpath}\");\n"
                content += "  }\n\n"
            content += "}\n"
            filename = f"{cls['name']}_po.{ext}"
        
        filepath = OUTPUT_DIR / filename
        filepath.write_text(content, encoding='utf-8')
        files.append({'name': filename, 'content': content})
    
    return files


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML.encode('utf-8'))
        elif self.path.startswith('/api/download'):
            qs = parse_qs(urlparse(self.path).query)
            fname = qs.get('f', [''])[0]
            if fname:
                fpath = OUTPUT_DIR / fname
                if fpath.exists():
                    self.send_response(200)
                    self.send_header('Content-Type', 'text/plain')
                    self.send_header('Content-Disposition', f'attachment; filename="{fname}"')
                    self.end_headers()
                    self.wfile.write(fpath.read_bytes())
                    return
            self.send_response(404)
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        if self.path == '/api/convert':
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length).decode('utf-8')
            
            try:
                data = json.loads(body)
                source = data.get('source', '')
                lang = data.get('lang', 'ts')
                
                if not source.strip():
                    raise ValueError('No Java source provided')
                
                classes = simple_java_parse(source)
                if not classes:
                    raise ValueError('No Java classes found in code')
                
                files = to_playwright(classes, lang)
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                resp = json.dumps({'status': 'ok', 'files': files})
                self.wfile.write(resp.encode('utf-8'))
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                resp = json.dumps({'error': str(e)})
                self.wfile.write(resp.encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        pass  # Suppress logging


if __name__ == '__main__':
    try:
        with socketserver.TCPServer(("", PORT), Handler) as server:
            print("=" * 70)
            print("CONVERTER UI RUNNING")
            print("=" * 70)
            print(f"✓ Open http://localhost:{PORT} in your browser")
            print("✓ Paste Java code → Select language → Click Convert")
            print("✓ Press Ctrl+C to stop")
            print("=" * 70)
            server.serve_forever()
    except Exception as e:
        print(f"Error: {e}")
        import time
        time.sleep(5)

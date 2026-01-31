const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(bodyParser.json({ limit: '5mb' }));
app.use(express.static(path.join(__dirname, 'public')));

const TMP_INPUT = path.join(__dirname, '.tmp', 'input');
const OUTPUT_DIR = path.join(__dirname, 'output');

function ensureDir(dir) {
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
}

ensureDir(TMP_INPUT);
ensureDir(OUTPUT_DIR);

app.post('/convert', async (req, res) => {
  try {
    const javaSource = (req.body && req.body.source) ? req.body.source : '';
    const lang = (req.body && req.body.lang) ? req.body.lang : 'ts';
    if (!javaSource || !javaSource.trim()) return res.status(400).send('No Java source provided');

    const timestamp = Date.now();
    const srcName = `Uploaded_${timestamp}.java`;
    const srcPath = path.join(TMP_INPUT, srcName);
    fs.writeFileSync(srcPath, javaSource, 'utf8');

    // Run AST-based converter
    const converter = spawn('python', [path.join('tools', 'convert.py'), srcPath, '--out-dir', OUTPUT_DIR, '--lang', lang]);
    let convOut = '';
    converter.stdout.on('data', (data) => { convOut += data.toString(); });
    converter.stderr.on('data', (data) => { convOut += data.toString(); });

    converter.on('close', (code) => {
      try {
        const baseName = path.parse(srcName).name;
        const mappingPath = path.join(OUTPUT_DIR, `${baseName}.mapping.json`);
        let mapping = null;
        if (fs.existsSync(mappingPath)) {
          mapping = JSON.parse(fs.readFileSync(mappingPath, 'utf8'));
        }

        const files = [];
        if (mapping && Array.isArray(mapping.generated)) {
          for (const f of mapping.generated) {
            try {
              const p = path.isAbsolute(f) ? f : path.join(OUTPUT_DIR, path.basename(f));
              const content = fs.readFileSync(p, 'utf8');
              files.push({ path: path.basename(p), content });
            } catch (e) {
              // ignore individual file read errors
            }
          }
        } else {
          // fallback: return any files in OUTPUT_DIR with recent timestamp
          const recent = fs.readdirSync(OUTPUT_DIR).filter(n => n.includes(String(timestamp)));
          for (const r of recent) {
            try { files.push({ path: r, content: fs.readFileSync(path.join(OUTPUT_DIR, r), 'utf8') }); } catch (e) {}
          }
        }

        res.json({ status: 'ok', converterOutput: convOut.trim(), mapping, files });
      } catch (e) {
        res.status(500).send('Conversion finished but failed to collect outputs: ' + e.message);
      }
    });
  } catch (err) {
    res.status(500).send(err.message);
  }
});

app.get('/outputs/:file', (req, res) => {
  const file = req.params.file;
  const p = path.join(OUTPUT_DIR, file);
  if (!fs.existsSync(p)) return res.status(404).send('Not found');
  res.sendFile(p);
});

app.listen(PORT, () => {
  console.log(`Converter UI listening on http://localhost:${PORT}`);
});

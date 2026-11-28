// php_lint.mjs - syntax-check PHP files with PHP compiled to WebAssembly (no native PHP needed).
//
// Usage:  node php_lint.mjs <php-version> <dir-or-file> [...]
//         node php_lint.mjs 7.4 ./examples/plugin-testimonials/after
//
// Needs:  npm i @php-wasm/node @php-wasm/universal   (run from this folder, or set NODE_PATH)
// Method: token_get_all( $src, TOKEN_PARSE ) throws ParseError exactly like `php -l` would.
// Output: one JSON line per file {php, file, ok, error}; exit code 1 when any file fails.
import { PHP } from '@php-wasm/universal';
import { loadNodeRuntime } from '@php-wasm/node';
import fs from 'node:fs';
import path from 'node:path';

const [version, ...targets] = process.argv.slice(2);
if (!version || !targets.length) {
  console.error('usage: node php_lint.mjs <php-version> <dir-or-file> [...]');
  process.exit(2);
}

function* walk(p) {
  const st = fs.statSync(p);
  if (st.isFile()) {
    if (p.endsWith('.php')) yield p;
    return;
  }
  for (const e of fs.readdirSync(p, { withFileTypes: true })) {
    if (e.name === 'node_modules' || e.name === '.git') continue;
    yield* walk(path.join(p, e.name));
  }
}

const php = new PHP(await loadNodeRuntime(version, { emscriptenOptions: { processId: process.pid } }));
php.writeFile('/tmp/lint.php', '');
let failed = 0;
let total = 0;
for (const t of targets) {
  for (const f of walk(t)) {
    total++;
    php.writeFile('/tmp/lint.php', fs.readFileSync(f));
    const r = await php.run({
      code: `<?php
        try { token_get_all( file_get_contents( '/tmp/lint.php' ), TOKEN_PARSE ); echo 'OK'; }
        catch ( ParseError $e ) { echo 'ERR line ' . $e->getLine() . ': ' . $e->getMessage(); }`,
    });
    const out = r.text.trim();
    const ok = out === 'OK';
    if (!ok) failed++;
    console.log(JSON.stringify({ php: version, file: f.split(path.sep).join('/'), ok, error: ok ? null : out }));
  }
}
console.error(`php ${version}: ${total - failed}/${total} files parse cleanly`);
process.exit(failed ? 1 : 0);

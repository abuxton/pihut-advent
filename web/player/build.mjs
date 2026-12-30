// Builds the lesson player into built/.
//
//   npm ci && node build.mjs            from the copy of Velxio's files in velxio/
//   node build.mjs --from <checkout>    take newer files from a Velxio checkout first
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const copy = path.join(here, 'velxio');
const out = path.join(here, 'built');
const firmware = 'micropython-rp2040.uf2';

async function bundle(velxio) {
  fs.mkdirSync(out, { recursive: true });
  const result = await build({
    entryPoints: [path.join(here, 'src/player.ts')],
    outfile: path.join(out, 'player.js'),
    bundle: true, format: 'esm', target: 'es2022', minify: true, metafile: true, logLevel: 'error',
    nodePaths: [path.join(here, 'node_modules')],
    tsconfigRaw: {},
    define: { 'import.meta.env': '{}' },
    banner: { js: '/* Pico lesson player. AGPL-3.0-only. Source: https://github.com/abuxton/pihut-advent/tree/main/web/player\n   Built from Velxio (C) David Montero Crespo and contributors, https://github.com/davidmonterocrespo24/velxio */' },
    plugins: [{
      name: 'velxio',
      setup(b) {
        b.onResolve({ filter: /^velxio\// }, (a) => b.resolve('./' + a.path.slice(7), { kind: a.kind, resolveDir: velxio }));
        // Velxio asks its bundler for a file's address with "?url". Here the file goes next to player.js.
        b.onResolve({ filter: /\?url$/ }, (a) => ({ path: a.path.slice(0, -4), namespace: 'url' }));
        b.onLoad({ filter: /.*/, namespace: 'url' }, (a) => {
          const name = path.basename(a.path);
          fs.copyFileSync(path.join(here, 'node_modules', a.path), path.join(out, name));
          return { contents: `export default new URL('./${name}', import.meta.url).href` };
        });
      },
    }],
  });
  return Object.keys(result.metafile.inputs).map((f) => path.resolve(f)).filter((f) => f.startsWith(velxio + path.sep));
}

const from = process.argv.indexOf('--from');
if (from > 0) {
  const checkout = path.resolve(process.argv[from + 1]);
  const source = path.join(checkout, 'frontend/src');
  const used = await bundle(source);
  fs.rmSync(copy, { recursive: true, force: true });
  for (const file of used) {
    const to = path.join(copy, path.relative(source, file));
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(file, to);
  }
  fs.copyFileSync(path.join(checkout, 'LICENSE'), path.join(copy, 'LICENSE'));
  fs.copyFileSync(path.join(checkout, 'frontend/public/firmware', firmware), path.join(out, firmware));
  const commit = execFileSync('git', ['-C', checkout, 'rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
  fs.writeFileSync(path.join(copy, 'COMMIT'), commit + '\n');
  console.log(`Copied ${used.length} files from Velxio ${commit.slice(0, 7)}`);
}
await bundle(copy);
fs.copyFileSync(path.join(here, 'player.css'), path.join(out, 'player.css'));
for (const f of fs.readdirSync(out)) console.log(`${String(Math.round(fs.statSync(path.join(out, f)).size / 1024)).padStart(5)} KB  built/${f}`);

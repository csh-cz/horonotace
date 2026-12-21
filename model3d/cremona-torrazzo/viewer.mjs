// Bundle the player and the exported GLB into a single offline file.
import { readFileSync, writeFileSync } from 'node:fs';
import { buildSync } from './build/player/node_modules/esbuild/lib/main.js';
import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('.', import.meta.url)));

const source = readFileSync('viewer.html', 'utf8');
const lib = buildSync({
  stdin: { contents: source.split('<script type="module">')[1].split('</script>')[0],
           resolveDir: process.cwd() + '/build/player' },
  bundle: true, minify: true, write: false, format: 'iife'
}).outputFiles[0].text;
const license = readFileSync('build/player/node_modules/three/LICENSE', 'utf8');
const glb = readFileSync('cremona-torrazzo.glb').toString('base64');
writeFileSync('build/cremona.html', source.split('<script type="importmap">')[0] +
  '<!-- ' + license + ' -->\n<script>window.embedded="' + glb + '";\n' +
  lib.replaceAll('</script>', '<\\/script>') + '</script>');

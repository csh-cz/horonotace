// Bundle the player and the exported GLB into a single offline file.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
export function bundle(url, name, output) {
  const { buildSync } = createRequire(url)('./build/player/node_modules/esbuild/lib/main.js');
  process.chdir(fileURLToPath(new URL('.', url)));

  const source = readFileSync('viewer.html', 'utf8');
  const lib = buildSync({
    stdin: { contents: source.split('<script type="module">')[1].split('</script>')[0],
             resolveDir: process.cwd() },
    nodePaths: [process.cwd() + '/build/player/node_modules'],
    bundle: true, minify: true, write: false, format: 'iife'
  }).outputFiles[0].text;
  const license = readFileSync('build/player/node_modules/three/LICENSE', 'utf8');
  const glb = readFileSync(name + '.glb').toString('base64');
  writeFileSync('build/' + output + '.html', source.split('<script type="importmap">')[0] +
    '<!-- ' + license + ' -->\n<script>window.embedded="' + glb + '";\n' +
    lib.replaceAll('</script>', '<\\/script>') + '</script>');
}

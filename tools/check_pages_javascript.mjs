#!/usr/bin/env node
// Parse the actual generated scripts and execute only inert-data hydrators in a
// restricted Node context. This is not a browser or a remote-service test.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(path.join(root, 'web/public-release/package.json'));
const {parse} = require('acorn');
const site = path.resolve(process.argv[2] || path.join(root, '_site'));
const manifest = JSON.parse(fs.readFileSync(path.join(site, 'migration-manifest.json'), 'utf8'));
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const scripts = new Map();
for (const item of manifest.scripts) scripts.set(item.output_path, item.type === 'module' ? 'module' : 'script');
for (const item of manifest.data) scripts.set(item.hydrator_path, 'script');
for (const item of manifest.helpers) if (/\.m?js$/.test(item.output_path)) scripts.set(item.output_path, 'script');
for (const item of manifest.assets) {
  if (item.original_path.startsWith('assets/js/')) {
    scripts.set(item.runtime_path || item.original_path, 'module');
  }
}

let parsed = 0, hydrated = 0;
for (const [relative, sourceType] of scripts) {
  const code = fs.readFileSync(path.join(site, relative), 'utf8');
  try { parse(code, {ecmaVersion: 'latest', sourceType}); }
  catch (error) { throw new Error(`Generated JavaScript syntax failed: ${relative}: ${error.message}`); }
  parsed++;
}
for (const item of manifest.data) {
  const expected = fs.readFileSync(path.join(site, item.raw_path));
  let visits = 0;
  const node = {textContent: ''};
  const context = vm.createContext({document: Object.freeze({getElementById(id) {
    if (id !== item.id) throw new Error(`Unexpected hydration target: ${id}`);
    visits++;
    return node;
  }})}, {codeGeneration: {strings: false, wasm: false}});
  const code = fs.readFileSync(path.join(site, item.hydrator_path), 'utf8');
  new vm.Script(code, {filename: item.hydrator_path}).runInContext(context, {timeout: 1000});
  const actual = Buffer.from(node.textContent, 'utf8');
  if (visits !== 1 || !expected.equals(actual) || hash(actual) !== item.source_sha256) {
    throw new Error(`Generated hydrator changed payload bytes: ${item.id}`);
  }
  hydrated++;
}
console.log(JSON.stringify({passed:true, parsed_scripts:parsed, executed_hydrators:hydrated,
  scope:'Generated JavaScript syntax and exact synchronous payload hydration in restricted Node; no browser, GPU, network, or provider calls'}, null, 2));

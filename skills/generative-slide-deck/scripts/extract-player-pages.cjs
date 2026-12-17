#!/usr/bin/env node
'use strict';

// Inspect literal JSON arrays; never evaluate HTML or its JavaScript.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

function readJsonArray(text, name) {
  if (!/^[A-Za-z_$][A-Za-z0-9_$]*$/.test(name)) {
    throw new Error('Invalid array identifier: ' + name);
  }
  const escaped = name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const pattern = new RegExp('^[ \\t]*(?:const|let|var)[ \\t]+' + escaped + '[ \\t]*=[ \\t]*\\[', 'gm');
  const matches = [...text.matchAll(pattern)];
  if (matches.length !== 1) {
    throw new Error('Expected one line-start JSON array declaration for ' + name + '; found ' + matches.length);
  }
  const start = matches[0].index + matches[0][0].length - 1;
  let quoted = false;
  let escapedChar = false;
  let depth = 0;
  for (let i = start; i < text.length; i++) {
    const char = text[i];
    if (quoted) {
      if (escapedChar) escapedChar = false;
      else if (char === '\\') escapedChar = true;
      else if (char === '"') quoted = false;
    } else if (char === '"') {
      quoted = true;
    } else if (char === '[') {
      depth++;
    } else if (char === ']' && --depth === 0) {
      if (!/^[ \t\r\n]*;/.test(text.slice(i + 1))) {
        throw new Error('Expected a semicolon after the literal JSON array: ' + name);
      }
      return JSON.parse(text.slice(start, i + 1));
    }
  }
  throw new Error('Unterminated JSON array: ' + name);
}

function readPages(text, sourcesName = 'sources', namesName = 'sourceNames') {
  const sources = readJsonArray(text, sourcesName);
  const names = readJsonArray(text, namesName);
  if (!sources.length || sources.length !== names.length) {
    throw new Error('Page and filename arrays must have the same nonzero length');
  }
  const used = new Set();
  return sources.map((source, index) => {
    const name = names[index];
    if (typeof source !== 'string' || !source.trim()) {
      throw new Error('Page ' + (index + 1) + ' must be a nonempty HTML string');
    }
    if (typeof name !== 'string' || !/\.html$/i.test(name) ||
        /[<>:"/\\|?*\x00-\x1f]/.test(name) || /[. ]$/.test(name) ||
        /^(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)/i.test(name)) {
      throw new Error('Unsafe page filename at index ' + index);
    }
    const key = name.toLowerCase();
    if (used.has(key)) throw new Error('Duplicate page filename: ' + name);
    used.add(key);
    return { name, source };
  });
}

function run(argv) {
  const usage = 'node extract-player-pages.cjs --input PLAYER.html [--out NEW_DIRECTORY] [--sources sources] [--names sourceNames]';
  if (argv.length === 1 && argv[0] === '--help') {
    process.stdout.write(usage + '\n');
    return;
  }
  const args = {};
  for (let i = 0; i < argv.length; i += 2) {
    const key = argv[i];
    if (!['--input', '--out', '--sources', '--names'].includes(key) ||
        args[key] !== undefined || !argv[i + 1] || argv[i + 1].startsWith('--')) {
      throw new Error('Invalid arguments. ' + usage);
    }
    args[key] = argv[i + 1];
  }
  if (!args['--input']) throw new Error(usage);
  const input = path.resolve(args['--input']);
  const pages = readPages(fs.readFileSync(input, 'utf8'), args['--sources'], args['--names']);
  let output = null;
  if (args['--out']) {
    output = path.resolve(args['--out']);
    if (fs.existsSync(output)) throw new Error('Output directory already exists; refusing to overwrite: ' + output);
    fs.mkdirSync(output, { recursive: true });
    for (const page of pages) {
      fs.writeFileSync(path.join(output, page.name), page.source, { encoding: 'utf8', flag: 'wx' });
    }
  }
  process.stdout.write(JSON.stringify({
    input,
    output,
    pageCount: pages.length,
    resourcesCopied: false,
    pages: pages.map(page => ({
      name: page.name,
      bytes: Buffer.byteLength(page.source, 'utf8'),
      sha256: crypto.createHash('sha256').update(page.source, 'utf8').digest('hex')
    }))
  }, null, 2) + '\n');
}

module.exports = { readJsonArray, readPages };
if (require.main === module) {
  try {
    run(process.argv.slice(2));
  } catch (error) {
    process.stderr.write(error.message + '\n');
    process.exitCode = 1;
  }
}

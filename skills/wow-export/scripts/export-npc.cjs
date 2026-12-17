const fs = require('node:fs');
const path = require('node:path');
const { parseArgs } = require('node:util');

const { values: args } = parseArgs({ options: Object.fromEntries(
  ['app', 'client', 'product', 'build', 'name', 'run', 'npc-id', 'display-id']
    .map(key => [key, { type: 'string' }])
) });
for (const key of ['app', 'client', 'product', 'build', 'name', 'run']) {
  if (!args[key]?.trim()) throw Error('Missing --' + key);
}

async function run() {
  const app = path.resolve(args.app);
  const root = path.resolve(args.run);
  const work = path.join(root, '过程');
  const out = path.join(root, '交付');
  const manifest = JSON.parse(fs.readFileSync(path.join(app, 'package.json')));
  if (manifest.name !== 'wow.export' || manifest.version !== '0.2.21')
    throw Error('Use the installed version’s Creatures exporter for this version.');
  fs.mkdirSync(work, { recursive: true });
  fs.mkdirSync(out, { recursive: true });
  if (fs.readdirSync(out).length) throw Error('Choose a fresh run directory.');

  // Use the installed distribution with an isolated profile and export directory.
  global.nw = { App: { dataPath: work, manifest, argv: [] } };
  global.BUILD_RELEASE = true;
  const bundle = fs.readFileSync(path.join(app, 'src/app.js'), 'utf8');
  const end = bundle.lastIndexOf('// src/app.js');
  if (end < 0) throw Error('Unexpected distribution layout');
  const modules = new Function('require', bundle.slice(0, end) +
    '\nreturn { constants:require_constants, core:require_core, locale:require_locale_flags, local:require_casc_source_local, db:require_db2, buffer:require_buffer, blp:require_blp, exporter:require_M2Exporter }')(require);
  modules.constants().INSTALL_PATH = app;
  const core = modules.core();
  core.view = core.makeNewView();
  core.progressLoadingScreen = async () => {};
  const defaults = fs.readFileSync(path.join(app, 'src/default_config.jsonc'), 'utf8').replace(/^\s*\/\/.*$/gm, '');
  const config = Object.assign(JSON.parse(defaults), {
    cascLocale: modules.locale().flags.zhCN, modelsExportTextures: true,
    modelsExportAnimations: false, enableSharedTextures: false, pathFormat: 'posix',
    exportDirectory: out, overwriteFiles: true
  });
  core.view.config = config;
  core.view.$watch = (_, callback) => { callback(config.cascLocale); return () => {}; };
  const casc = new (modules.local())(path.resolve(args.client));
  await casc.init();
  casc.build = casc.builds.find(b => b.Product === args.product && b.Version === args.build && String(b.Active) === '1');
  if (!casc.build) throw Error('Active product/build missing from .build.info');
  core.view.casc = casc;

  const tables = { Creature: 841631, CreatureDisplayInfo: 1108759, CreatureModelData: 1365368 };
  const BufferWrapper = modules.buffer();
  for (const table of Object.keys(tables)) {
    const file = path.join(work, table + '.dbd');
    if (fs.existsSync(file)) continue;
    const response = await fetch(config.dbdURL.replace('%s', table), { signal: AbortSignal.timeout(20000) });
    if (!response.ok) throw Error('DBD download failed: ' + table + ' ' + response.status);
    const body = await response.text();
    if (!body.startsWith('COLUMNS')) throw Error('Invalid DBD: ' + table);
    fs.writeFileSync(file, body);
  }
  casc.cache = { getFile: async name => {
    const file = path.join(work, path.basename(name));
    return fs.existsSync(file) ? new BufferWrapper(fs.readFileSync(file)) : null;
  }};
  casc.initializeRemoteCASC = async () => { throw Error('Local file unavailable. Load the same build through wow.export with CDN fallback.'); };
  await casc.loadConfigs();
  await casc.loadIndexes();
  await casc.loadEncoding();
  await casc.loadRoot();
  casc.getVirtualFileByName = file => casc.getFile(tables[path.basename(file, '.db2')], true);
  const db = modules.db();
  const rows = await db.Creature.getAllRows();
  const matches = [...rows].filter(([id, row]) => row.Name_lang === args.name && (!args['npc-id'] || String(id) === args['npc-id']));
  if (matches.length !== 1) throw Error('Exact zhCN matches: ' + JSON.stringify(matches.map(([id,row]) => [id,row.DisplayID])));
  const [id, row] = matches[0];
  const displays = [...new Set(row.DisplayID.filter(Boolean))];
  const did = args['display-id'] ? Number(args['display-id']) : displays[0];
  if (!displays.includes(did) || (!args['display-id'] && displays.length > 1))
    throw Error('Select a linked --display-id: ' + JSON.stringify(displays));
  const display = await db.CreatureDisplayInfo.getRow(did);
  if (!display || display.ExtendedDisplayInfoID) throw Error('Use the application’s Creatures page for this display and its customization.');
  const model = await db.CreatureModelData.getRow(display.ModelID);
  if (!model?.FileDataID) throw Error('Model file ID missing');
  const proof = {
    name: args.name, product: args.product, build: args.build, buildKey: casc.build.BuildKey, locale: 'zhCN',
    Creature: { id, row }, CreatureDisplayInfo: { id: did, row: display },
    CreatureModelData: { id: display.ModelID, row: model }
  };
  fs.writeFileSync(path.join(work, 'DB2记录.json'), JSON.stringify(proof, (_,v) => typeof v === 'bigint' ? String(v) : v, 2));
  const variants = display.TextureVariationFileDataID || [];
  for (const texture of new Set(variants.filter(Boolean))) {
    const blp = new (modules.blp())(await casc.getFile(texture));
    await blp.saveToPNG(path.join(out, texture + '.png'));
  }
  const exporter = new (modules.exporter())(await casc.getFile(model.FileDataID), variants, model.FileDataID);
  const helper = { isCancelled: () => false, setCurrentTaskName() {}, setCurrentTaskValue() {}, setCurrentTaskMax() {} };
  const stem = args.name.replace(/[<>:"/\\|?*\x00-\x1f]/g, '_').replace(/[. ]+$/, '') || String(id);
  await exporter.exportAsOBJ(path.join(out, stem + '.obj'), false, helper, []);
  await exporter.exportAsGLTF(path.join(out, stem + '.glb'), helper, 'glb');
  console.log(JSON.stringify({ id, display: did, model: model.FileDataID, stem, directory: out }));
}
run().catch(e => { console.error(e.message); process.exitCode = 1; });

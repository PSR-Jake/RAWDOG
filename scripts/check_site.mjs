// Automated verification for the RWDCat web catalog.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  parseCoordinateQuery,
  angularSeparationArcmin,
  formatRA,
  formatDec,
  formatSeparation,
} from '../assets/js/coords.js';
import { selectedCSV, displayClasses, formatSci } from '../assets/js/format.js';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// 1. Coordinate parser & cone search tests
const p1 = parseCoordinateQuery('16:21:47.3 -22:53:11');
assert.ok(p1, 'Should parse colon sexagesimal');
assert.ok(Math.abs(p1.raDeg - 245.44708) < 0.002);
assert.ok(Math.abs(p1.decDeg - (-22.88639)) < 0.002);

const p2 = parseCoordinateQuery('16h21m47.3s -22d53m11s');
assert.ok(p2 && Math.abs(p2.raDeg - p1.raDeg) < 1e-4 && Math.abs(p2.decDeg - p1.decDeg) < 1e-4);

const p3 = parseCoordinateQuery('16 21 47.3 -22 53 11');
assert.ok(p3 && Math.abs(p3.raDeg - p1.raDeg) < 1e-4);

const p4 = parseCoordinateQuery('245.447, -22.886');
assert.ok(p4 && Math.abs(p4.raDeg - 245.447) < 1e-6 && Math.abs(p4.decDeg - (-22.886)) < 1e-6);

// Non-coordinates must return null
for (const bad of ['AR Sco', '6050296829033196032', 'J1912-4410', '12 34', 'AE Aqr', '400.0 -10.0', '10.0 -95.0']) {
  assert.equal(parseCoordinateQuery(bad), null, `Should not parse "${bad}" as coordinates`);
}

// Angular separation sanity
assert.ok(Math.abs(angularSeparationArcmin(0, 0, 0, 1) - 60) < 1e-6);
assert.ok(Math.abs(angularSeparationArcmin(0, 0, 180, 0) - 10800) < 1e-4);
assert.equal(formatRA(245.44708, 1), '16:21:47.3');
assert.equal(formatDec(-22.88639, 0), '−22:53:11');
assert.equal(formatSeparation(0.5), '30.0″');
assert.equal(formatSeparation(5), '5.00′');
assert.equal(formatSeparation(120), '2.00°');

// 2. Class display deduplication & formatting
assert.deepEqual(displayClasses('cataclysmic_variable; magnetic_cv'), ['magnetic_cv']);
assert.deepEqual(displayClasses('long_period_transient; long_period_radio_transient'), ['long_period_radio_transient']);
assert.ok(formatSci(4.9e30).includes('10<sup>30</sup>'));

// 3. Verify all 59 systems & JSON/CSV integrity
const index = JSON.parse(fs.readFileSync(path.join(root, 'assets/phase-d-v1/index.json'), 'utf8'));
const coords = JSON.parse(fs.readFileSync(path.join(root, 'assets/table_coordinates_fk5_j2000.json'), 'utf8'));
assert.equal(index.systems.length, 59);
assert.equal(coords.systems.length, 59);

// Verify cone search finds AR Sco near its J2000 coordinates
const arScoCoord = coords.systems.find((s) => s.source_name === 'AR Sco');
assert.ok(arScoCoord);
const sepArSco = angularSeparationArcmin(p1.raDeg, p1.decDeg, arScoCoord.ra_deg, arScoCoord.dec_deg);
assert.ok(sepArSco < 0.2, `Expected AR Sco within 0.2', got ${sepArSco}'`);

// Verify every per-source JSON exists
for (const s of index.systems) {
  const sciPath = path.join(root, 'assets/phase-d-v1/sources', `${s.token}.json`);
  const evPath = path.join(root, 'assets/sources', `${s.token}.json`);
  assert.ok(fs.existsSync(sciPath), `Missing ${sciPath}`);
  assert.ok(fs.existsSync(evPath), `Missing ${evPath}`);
}

// Verify CSV export works cleanly against real rawdog_systems_core.csv
const coreCsv = fs.readFileSync(path.join(root, 'data/phase-c-v1/generated/rawdog_systems_core.csv'), 'utf8');
const subsetIds = index.systems.slice(0, 5).map((s) => s.source_id);
const exported = selectedCSV(coreCsv, 'source_id', subsetIds);
const lines = exported.trim().split('\r\n');
assert.equal(lines.length, 6, 'Header + 5 selected rows');

// 4. Verify all local href/src/data assets in index.html exist
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const refs = [...html.matchAll(/\b(?:href|src|data)="([^"#][^"]*)"/g)].map((m) => m[1]);
for (const ref of refs) {
  if (/^https?:\/\//i.test(ref)) continue;
  const clean = ref.split('?')[0].split('#')[0];
  const full = path.join(root, clean);
  assert.ok(fs.existsSync(full), `Broken local asset in index.html: ${ref}`);
}

// 5. Verify RWDCat branding in user-facing text (allow frozen v1.0.x-v1.1.0 filenames & localStorage fallback)
const visibleText = html
  .replace(/<script[\s\S]*?<\/script>/g, '')
  .replace(/\b(?:href|src|data)="[^"]*"/g, '')
  .replace(/rawdog_systems_core\.csv/g, '');
assert.equal(/rawdog/i.test(visibleText), false, 'Found stray RAWDOG branding in visible HTML text');
const cff = fs.readFileSync(path.join(root, 'CITATION.cff'), 'utf8');
assert.equal(/rawdog/i.test(cff), false, 'Found stray RAWDOG branding in CITATION.cff');

console.log(`PASS: coords, cone search, formatting, 59 source bundles, CSV export, RWDCat branding, and ${refs.filter((r) => !/^https?:/.test(r)).length} local HTML asset links verified.`);

// Exercise the same normalized records used by the source drawer.
const { renderRadioTable } = await import('../assets/js/drawer.js');
const { summarizeRadio } = await import('../assets/js/data.js');
const checkedRows = new Map();
for (const sys of index.systems) {
  const bundle = JSON.parse(fs.readFileSync(path.join(root, 'assets/phase-d-v1/sources', sys.token + '.json')));
  for (const row of bundle.radio) {
    const id = row.radio_record_id;
    checkedRows.set(id, { ...bundle.radio_normalized[id], ...row, image: bundle.image[id] });
  }
}
for (const [id, patterns] of [
  ['M03003', [/3,000–5,000 µJy/, /Unknown/, /Unclassified/, /Uncensored/]],
  ['M06850', [/&gt; 1,100 µJy/, /Lower limit/]],
  ['M04481', [/&lt; 30.00 µJy beam⁻¹/, /Upper limit/]],
  ['R0002', [/Marginal reported signal/, /Detection/]],
  ['R0044', [/Secure reported detection/, /Detection/]],
]) {
  const html = renderRadioTable([checkedRows.get(id)], {}, {});
  for (const pattern of patterns) assert.match(html, pattern);
}
assert.equal(summarizeRadio([], ['Reported flux; significance not harmonized']).hasDetection, false);
assert.equal(summarizeRadio([checkedRows.get('R0002')]).hasDetection, true);

const { limitMarker, PRESETS } = await import('../assets/js/figures.js');
for (const [x, y, axes] of [[false, false, ''], [true, false, 'x'], [false, true, 'y'], [true, true, 'xy']]) {
  const marker = limitMarker(x, y);
  assert.equal(marker.axes, axes);
  assert.equal(marker.path.includes('H-11'), x);
  assert.equal(marker.path.includes('V11'), y);
}
const luminosityPoint = PRESETS['lrad-lx'].getPoint({
  radioSummary: {repLnu: 1e19, repLnuIsUL: false},
  xraySummary: {repLx: 1e30, repLxIsUL: true},
});
assert.ok(luminosityPoint.xUL && !luminosityPoint.yUL);

// Check provenance against the full source bundles behind each plotted luminosity.
const { loadCatalog } = await import('../assets/js/data.js');
const nativeFetch = globalThis.fetch;
try {
  globalThis.fetch = async file => ({ ok: true, json: async () => JSON.parse(fs.readFileSync(path.join(root, file))) });
  const catalog = await loadCatalog();
  for (const sys of catalog.systems) {
    const bundle = JSON.parse(fs.readFileSync(path.join(root, 'assets/phase-d-v1/sources', sys.token + '.json')));
    for (const [kind, summary, value, field] of [
      ['radio', sys.radioSummary, sys.radioSummary.repLnu, 'radio_record_id'],
      ['xray', sys.xraySummary, sys.xraySummary.repLx, 'measurement_id'],
    ]) {
      if (value === null) continue;
      assert.ok(bundle[kind].some(r => r[field] === summary.representative.id), sys.source_name + ' ' + kind);
    }
  }
  const ilt = catalog.systems.find(sys => sys.source_name === 'ILT J1101+5521');
  const point = PRESETS['lrad-lx'].getPoint(ilt);
  assert.ok(point.xUL && !point.yUL);
} finally {
  globalThis.fetch = nativeFetch;
}

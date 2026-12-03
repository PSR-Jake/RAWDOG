// Figures view: interactive Quick Scatter Explorer + synced Sky Map & Gaia CMD SVGs.

import { CLASS_META, primaryGroup, formatSciPlain, formatCompactNumber, esc, splitList } from './format.js';

import { loadSourceDetail } from './data.js';

export const PRESETS = {
  'spin-orb': {
    xLabel: 'Orbital period P_orb (h)',
    yLabel: 'WD spin or radio recurrence period (s)',
    getPoint: (s) => {
      if (s.porbH === null || !s.fastPeriod) return null;
      const syncInferred = (s.orbital_period_provenance || '').startsWith('inferred_from_') ||
        (s.wd_spin_period_provenance || '').startsWith('inferred_from_');
      return {
        x: s.porbH,
        y: s.fastPeriod.value,
        xUL: false, yUL: false,
        syncInferred,
        xFmt: `${formatCompactNumber(s.porbH)} h`,
        yFmt: `${formatCompactNumber(s.fastPeriod.value)} s (${s.fastPeriod.kind}${syncInferred ? ', sync-inferred' : ''})`,
      };
    },
  },
  'lrad-lx': {
    xLabel: 'X-ray luminosity L_X (erg s⁻¹)',
    yLabel: 'Radio spectral luminosity Lν (erg s⁻¹ Hz⁻¹)',
    getPoint: (s, regime = 'all') => {
      const lx = s.xraySummary.repLx;
      const rSum = s.radioSummaries?.[regime] || s.radioSummary;
      const lnu = rSum.repLnu;
      if (lx === null || lnu === null || lx <= 0 || lnu <= 0) return null;
      return {
        x: lx,
        y: lnu,
        xUL: s.xraySummary.repLxIsUL, yUL: rSum.repLnuIsUL,
        xFmt: `${s.xraySummary.repLxIsUL ? '< ' : ''}${formatSciPlain(lx)} erg/s`,
        yFmt: `${rSum.repLnuIsUL ? '< ' : ''}${formatSciPlain(lnu)} erg/s/Hz`,
      };
    },
  },
  'dist-orb': {
    xLabel: 'Adopted distance (pc)',
    yLabel: 'Orbital period P_orb (h)',
    getPoint: (s) => {
      if (s.distancePc === null || s.porbH === null) return null;
      return {
        x: s.distancePc,
        y: s.porbH,
        xUL: false, yUL: false,
        xFmt: `${formatCompactNumber(s.distancePc)} pc`,
        yFmt: `${formatCompactNumber(s.porbH)} h`,
      };
    },
  },
  'dist-lrad': {
    xLabel: 'Adopted distance (pc)',
    yLabel: 'Radio spectral luminosity Lν (erg s⁻¹ Hz⁻¹)',
    getPoint: (s, regime = 'all') => {
      const rSum = s.radioSummaries?.[regime] || s.radioSummary;
      const lnu = rSum.repLnu;
      if (s.distancePc === null || lnu === null || lnu <= 0) return null;
      return {
        x: s.distancePc,
        y: lnu,
        xUL: false, yUL: rSum.repLnuIsUL,
        xFmt: `${formatCompactNumber(s.distancePc)} pc`,
        yFmt: `${rSum.repLnuIsUL ? '< ' : ''}${formatSciPlain(lnu)} erg/s/Hz`,
      };
    },
  },
};

function logTicks(minVal, maxVal) {
  const minExp = Math.floor(Math.log10(minVal));
  const maxExp = Math.ceil(Math.log10(maxVal));
  const span = Math.max(1, maxExp - minExp);
  const step = span > 6 ? 2 : 1;
  const ticks = [];
  for (let e = minExp; e <= maxExp; e += step) ticks.push(e);
  return { minExp, maxExp, ticks };
}

function expLabel(e) {
  if (e === 0) return '1';
  if (e === 1) return '10';
  if (e === 2) return '100';
  if (e === -1) return '0.1';
  return `10${String(e).replace('-', '−').replace(/\d/g, (d) => '⁰¹²³⁴⁵⁶⁷⁸⁹'[Number(d)])}`;
}

export function scatterShapeMarkup(group, fill, color, dashed = false) {
  const dash = dashed ? ' stroke-dasharray="3,2"' : '';
  switch (group) {
    case 'cataclysmic_variable':
      return `<rect x="-4.8" y="-4.8" width="9.6" height="9.6" fill="${fill}" stroke="${color}" stroke-width="2"${dash}/>`;
    case 'white_dwarf_pulsar':
      return `<polygon points="0,-6.5 6.5,0 0,6.5 -6.5,0" fill="${fill}" stroke="${color}" stroke-width="2"${dash}/>`;
    case 'long_period_radio_transient':
    case 'long_period_transient':
      return `<polygon points="0,-6.2 5.8,4.6 -5.8,4.6" fill="${fill}" stroke="${color}" stroke-width="2"${dash}/>`;
    case 'magnetic_cv':
    default:
      return `<circle r="5.2" fill="${fill}" stroke="${color}" stroke-width="2"${dash}/>`;
  }
}

export function limitMarker(xUL, yUL) {
  if (xUL && yUL) return { axes: 'xy', path: 'M0 0H-11m0 0 4 -3m-4 3 4 3 M0 0V11m0 0 -3 -4m3 4 3 -4' };
  if (xUL) return { axes: 'x', path: 'M0 0H-11m0 0 4 -3m-4 3 4 3' };
  if (yUL) return { axes: 'y', path: 'M0 0V11m0 0 -3 -4m3 4 3 -4' };
  return { axes: '', path: '' };
}

function measurementNote(sys, kind, science, value, refLinks, regime = 'all') {
  const radio = kind === 'radio';
  const pick = (radio ? (sys.radioSummaries?.[regime] || sys.radioSummary) : sys.xraySummary).representative;
  const row = science[kind].find(r => (radio ? r.radio_record_id : r.measurement_id) === pick.id);
  if (!row) return '<p>Measurement record unavailable.</p>';
  const band = radio
    ? (row.frequency_ghz ? row.frequency_ghz + ' GHz' : row.frequency_low_ghz && row.frequency_high_ghz ? row.frequency_low_ghz + '–' + row.frequency_high_ghz + ' GHz' : (row.frequency_original_text || ''))
    : (row.energy_low_kev && row.energy_high_kev ? row.energy_low_kev + '–' + row.energy_high_kev + ' keV' : row.energy_type) + (row.energy_type === 'bolometric' ? ' (bolometric)' : '');
  const epoch = row.time_iso || row.epoch_text || row.original_epoch_or_state;
  const link = '#source=' + encodeURIComponent(sys.source_id) + '&record=' + encodeURIComponent('science-' + kind + '-' + pick.id);
  const refs = splitList(row.reference_keys || row.primary_reference_key).map(key => {
    const url = refLinks[key]?.url;
    return url && /^https?:\/\//i.test(url) ? `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(key)}</a>` : esc(key);
  });
  return `<p><strong>${radio ? 'Radio Lν' : 'X-ray L_X'}</strong> ${esc(value)} · <a href="${link}">${esc(pick.id)}</a><br>
    ${esc(pick.method)} · ${radio ? 'Frequency' : 'Energy band'}: ${esc(band || 'Not reported')} · Epoch: ${esc(epoch || 'Not reported')} · State: ${esc(row.emission_state || 'Not reported')} · References: ${refs.join(', ') || 'Not reported'}</p>`;
}

export function createFiguresController({ systems, onSelectSource, onCopy }) {
  const svg = document.getElementById('quick-scatter-svg');
  const tooltip = document.getElementById('scatter-tooltip');
  const summaryEl = document.getElementById('scatter-summary');
  const presetSelect = document.getElementById('scatter-preset');
  const regimeWrap = document.getElementById('scatter-regime-wrap');
  const regimeSelect = document.getElementById('scatter-regime');
  const syncCheckbox = document.getElementById('figure-sync-filter');
  const syncCountEl = document.getElementById('figure-sync-count');
  const skyObj = document.getElementById('sky-plot');
  const cmdObj = document.getElementById('cmd-plot');
  const skyCountEl = document.getElementById('sky-count');
  const cmdCountEl = document.getElementById('cmd-count');

  const detail = document.getElementById('scatter-detail');
  let detailRequest = 0;
  let filteredTokens = new Set(systems.map((s) => s.token));

  function activeSystems() {
    if (!syncCheckbox.checked) return systems;
    return systems.filter((s) => filteredTokens.has(s.token));
  }

  function renderScatter() {
    ++detailRequest;
    detail.hidden = true;
    const presetKey = presetSelect.value;
    const isRadioPreset = presetKey === 'lrad-lx' || presetKey === 'dist-lrad';
    if (regimeWrap) regimeWrap.hidden = !isRadioPreset;
    const regime = isRadioPreset && regimeSelect ? regimeSelect.value : 'all';
    const preset = PRESETS[presetKey] || PRESETS['spin-orb'];
    const pool = activeSystems();
    const pts = [];
    for (const s of pool) {
      const p = preset.getPoint(s, regime);
      if (p && p.x > 0 && p.y > 0) pts.push({ sys: s, ...p });
    }

    const W = 820, H = 400;
    const pad = { top: 22, right: 26, bottom: 52, left: 72 };
    const pw = W - pad.left - pad.right;
    const ph = H - pad.top - pad.bottom;

    if (!pts.length) {
      svg.innerHTML = `<text x="${W / 2}" y="${H / 2}" text-anchor="middle" fill="var(--muted)" font-size="14">No systems in the current selection have both axes available.</text>`;
      summaryEl.textContent = '0 systems plotted';
      return;
    }

    const xs = pts.map((p) => p.x);
    const ys = pts.map((p) => p.y);
    const xMeta = logTicks(Math.min(...xs), Math.max(...xs));
    const yMeta = logTicks(Math.min(...ys), Math.max(...ys));
    const xMin = xMeta.minExp - 0.15, xMax = xMeta.maxExp + 0.15;
    const yMin = yMeta.minExp - 0.15, yMax = yMeta.maxExp + 0.15;

    const mapX = (v) => pad.left + ((Math.log10(v) - xMin) / (xMax - xMin)) * pw;
    const mapY = (v) => pad.top + ph - ((Math.log10(v) - yMin) / (yMax - yMin)) * ph;

    let markup = '';

    // Gridlines & ticks
    for (const e of xMeta.ticks) {
      const x = pad.left + ((e - xMin) / (xMax - xMin)) * pw;
      markup += `<line x1="${x}" y1="${pad.top}" x2="${x}" y2="${pad.top + ph}" stroke="var(--line)" stroke-dasharray="2,3"/>`;
      markup += `<text x="${x}" y="${pad.top + ph + 18}" text-anchor="middle" fill="var(--muted)" font-size="11" font-family="var(--font-mono)">${expLabel(e)}</text>`;
    }
    for (const e of yMeta.ticks) {
      const y = pad.top + ph - ((e - yMin) / (yMax - yMin)) * ph;
      markup += `<line x1="${pad.left}" y1="${y}" x2="${pad.left + pw}" y2="${y}" stroke="var(--line)" stroke-dasharray="2,3"/>`;
      markup += `<text x="${pad.left - 10}" y="${y + 4}" text-anchor="end" fill="var(--muted)" font-size="11" font-family="var(--font-mono)">${expLabel(e)}</text>`;
    }

    // Axes frame & titles
    markup += `<rect x="${pad.left}" y="${pad.top}" width="${pw}" height="${ph}" fill="none" stroke="var(--line-strong)"/>`;
    markup += `<text x="${pad.left + pw / 2}" y="${H - 12}" text-anchor="middle" fill="var(--ink-secondary)" font-size="12" font-weight="600">${esc(preset.xLabel)}</text>`;
    markup += `<text x="18" y="${pad.top + ph / 2}" text-anchor="middle" fill="var(--ink-secondary)" font-size="12" font-weight="600" transform="rotate(-90 18 ${pad.top + ph / 2})">${esc(preset.yLabel)}</text>`;

    // Data points
    pts.forEach((p, i) => {
      const cx = mapX(p.x);
      const cy = mapY(p.y);
      const grp = primaryGroup(p.sys);
      const color = (CLASS_META[grp] || CLASS_META.cataclysmic_variable).colorVar;
      const established = p.sys.white_dwarf_host_confidence === 'established';
      const fill = established ? color : 'var(--surface)';

      const marker = limitMarker(p.xUL, p.yUL);
      markup += `<g transform="translate(${cx} ${cy})" class="scatter-pt" data-limit="${marker.axes}" data-pt="${i}" tabindex="0" role="button" aria-label="${esc(p.sys.source_name)}" style="cursor:pointer">
        ${scatterShapeMarkup(grp, fill, color, Boolean(p.syncInferred))}
        ${marker.path ? `<path d="${marker.path}" fill="none" stroke="${color}" stroke-width="2"/>` : ''}
      </g>`;
    });

    svg.innerHTML = markup;
    summaryEl.textContent = `${pts.length} of ${pool.length} systems have both axes`;

    const showTip = (el, ev) => {
      const p = pts[Number(el.dataset.pt)];
      if (!p) return;
      const grp = CLASS_META[primaryGroup(p.sys)]?.short || '';
      tooltip.innerHTML = `<strong>${esc(p.sys.source_name)}</strong> <span style="opacity:.8">(${esc(grp)})</span><br>${esc(p.xFmt)} · ${esc(p.yFmt)}`;
      tooltip.hidden = false;
      const stageRect = svg.parentElement.getBoundingClientRect();
      const ptRect = el.getBoundingClientRect();
      const left = Math.min(Math.max(8, ptRect.left - stageRect.left + 12), stageRect.width - 240);
      const top = Math.max(8, ptRect.top - stageRect.top - 52);
      tooltip.style.left = `${left}px`;
      tooltip.style.top = `${top}px`;
    };

    svg.querySelectorAll('.scatter-pt').forEach((el) => {
      el.addEventListener('mouseenter', (ev) => showTip(el, ev));
      el.addEventListener('focus', (ev) => showTip(el, ev));
      el.addEventListener('mouseleave', () => { tooltip.hidden = true; });
      el.addEventListener('blur', () => { tooltip.hidden = true; });
      async function selectPoint() {
        const p = pts[Number(el.dataset.pt)];
        const request = ++detailRequest;
        detail.hidden = false;
        const source = `<a href="#source=${encodeURIComponent(p.sys.source_id)}">${esc(p.sys.source_name)}</a>`;
        detail.innerHTML = `<strong>${source}</strong><p>${esc(preset.xLabel)}: ${esc(p.xFmt)} · ${esc(preset.yLabel)}: ${esc(p.yFmt)}</p>`;
        if (presetKey !== 'lrad-lx' && presetKey !== 'dist-lrad') return;
        try {
          const { science, refLinks } = await loadSourceDetail(p.sys);
          if (request !== detailRequest) return;
          detail.insertAdjacentHTML('beforeend', measurementNote(p.sys, 'radio', science, p.yFmt, refLinks, regime));
          if (presetKey === 'lrad-lx') detail.insertAdjacentHTML('beforeend', measurementNote(p.sys, 'xray', science, p.xFmt, refLinks, regime));
          const copy = document.createElement('button');
          copy.className = 'btn btn-secondary btn-sm';
          copy.textContent = 'Copy measurement details';
          const notes = detail.innerText + '\n' + [...detail.querySelectorAll('a[href*="&record="]')].map(a => a.href).join('\n');
          copy.addEventListener('click', () => onCopy(notes, 'Measurement details copied'));
          detail.append(copy);
        } catch {
          if (request === detailRequest) detail.insertAdjacentHTML('beforeend', '<p>Could not load measurement provenance.</p>');
        }
      }
      el.addEventListener('click', selectPoint);
      el.addEventListener('keydown', (ev) => {
        if (ev.key === 'Enter' || ev.key === ' ') {
          ev.preventDefault();
          selectPoint();
        }
      });
    });
  }

  function bindSvgObject(obj, syncVisibility = true) {
    const doc = obj?.contentDocument;
    if (!doc || !doc.documentElement || doc.documentElement.dataset.rwdcatBound) return;
    const targets = doc.querySelectorAll('[data-source]');
    if (!targets.length) return;
    doc.documentElement.dataset.rwdcatBound = '1';
    for (const el of targets) {
      el.style.cursor = 'pointer';
      el.addEventListener('click', (ev) => {
        ev.preventDefault();
        onSelectSource(el.getAttribute('data-source'));
      });
      el.addEventListener('keydown', (ev) => {
        if (ev.key === 'Enter') {
          ev.preventDefault();
          onSelectSource(el.getAttribute('data-source'));
        }
      });
    }
    if (syncVisibility) syncSvgPlots();
  }

  function syncSvgPlots() {
    bindSvgObject(skyObj, false);
    bindSvgObject(cmdObj, false);
    const synced = syncCheckbox.checked;
    for (const [obj, isCmd, countEl] of [
      [skyObj, false, skyCountEl],
      [cmdObj, true, cmdCountEl],
    ]) {
      const doc = obj?.contentDocument;
      if (doc) {
        for (const p of doc.querySelectorAll('[data-token]')) {
          p.style.display = !synced || filteredTokens.has(p.getAttribute('data-token')) ? '' : 'none';
        }
      }
      const eligible = systems.filter((s) => !isCmd || s.cmd?.included === 'true');
      const matched = eligible.filter((s) => filteredTokens.has(s.token)).length;
      if (countEl) {
        countEl.textContent = `${synced ? matched : eligible.length} plotted / ${eligible.length} eligible${synced ? ' · filtered' : ''}${isCmd ? ` · ${systems.length - eligible.length} excluded` : ''}`;
      }
    }
  }

  skyObj?.addEventListener('load', () => bindSvgObject(skyObj));
  cmdObj?.addEventListener('load', () => bindSvgObject(cmdObj));
  presetSelect?.addEventListener('change', renderScatter);
  regimeSelect?.addEventListener('change', renderScatter);
  syncCheckbox?.addEventListener('change', () => {
    renderScatter();
    syncSvgPlots();
  });

  function updateFilteredTokens(tokens) {
    filteredTokens = tokens;
    syncCountEl.textContent = `${tokens.size}/${systems.length}`;
    renderScatter();
    syncSvgPlots();
  }

  // Try binding in case either SVG already loaded before JS ran
  bindSvgObject(skyObj);
  bindSvgObject(cmdObj);
  renderScatter();

  return { updateFilteredTokens, renderScatter, syncSvgPlots };
}

// Slide-over Source Sheet drawer: fast overview, measurements, external lookups, and collapsible provenance.

import { loadSourceDetail } from './data.js';
import { formatRA, formatDec, formatCoordPairAscii } from './coords.js';
import {
  esc, present, numOrNull, splitList, formatSci, formatCompactNumber,
  formatUnit, prettyLabel, symbolMarkup, classTagsHtml,
} from './format.js';

const COPY_SVG = `<svg viewBox="0 0 20 20" width="13" height="13" aria-hidden="true"><path fill="currentColor" d="M6 3a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h1v-1.5H6a.5.5 0 0 1-.5-.5V5a.5.5 0 0 1 .5-.5h5a.5.5 0 0 1 .5.5v1H13V5a2 2 0 0 0-2-2H6Zm3 4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h5a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2H9Zm-.5 2a.5.5 0 0 1 .5-.5h5a.5.5 0 0 1 .5.5v6a.5.5 0 0 1-.5.5H9a.5.5 0 0 1-.5-.5V9Z"/></svg>`;

function refUrl(key, refLinks, globalRefs, refObj) {
  const pref = refLinks?.[key]?.url;
  if (pref && /^https?:\/\//i.test(pref)) return pref;
  const g = globalRefs?.[key];
  if (g && /^https?:\/\//i.test(g)) return g;
  const pub = refObj?.public_reference_url || refObj?.stable_link;
  if (pub && /^https?:\/\//i.test(pub)) return pub;
  if (refObj?.ads_bibcode) return `https://ui.adsabs.harvard.edu/abs/${encodeURIComponent(refObj.ads_bibcode)}/abstract`;
  return null;
}

function renderRefLink(key, refLinks, globalRefs) {
  if (!present(key)) return '—';
  const url = refUrl(key, refLinks, globalRefs);
  return url ? `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(key)}</a>` : esc(key);
}

function formatRadioFlux(r) {
  const im = r.image;
  const prefix = r.censoring === 'upper_limit' ? '&lt; ' : r.censoring === 'lower_limit' ? '&gt; ' : '';
  if (im && Object.keys(im).length) {
    const v = im.image_limit_ujy_beam || im.image_value_ujy_beam ||
      (present(im.image_range_low_ujy_beam) && present(im.image_range_high_ujy_beam)
        ? `${formatCompactNumber(im.image_range_low_ujy_beam)}–${formatCompactNumber(im.image_range_high_ujy_beam)}` : null);
    if (v) return `${prefix}${typeof v === 'string' && v.includes('–') ? v : formatCompactNumber(v)} ${esc(formatUnit(im.image_unit || 'µJy beam⁻¹'))}`;
  }
  const val = r.limit_value || r.value || r.flux_limit_ujy || r.flux_value_ujy;
  if (present(val)) {
    const unit = r.unit ? formatUnit(r.unit) : 'µJy';
    return `${prefix}${formatCompactNumber(val)} ${esc(unit)}`;
  }
  if (present(r.range_low) && present(r.range_high)) {
    return `${formatCompactNumber(r.range_low)}–${formatCompactNumber(r.range_high)} ${esc(formatUnit(r.unit || 'µJy'))}`;
  }
  return '—';
}

function formatRadioLnu(r) {
  const prefix = r.censoring === 'upper_limit' ? '&lt; ' : r.censoring === 'lower_limit' ? '&gt; ' : '';
  if (present(r.lnu_limit_erg_s_hz)) return `${prefix}${formatSci(r.lnu_limit_erg_s_hz)}`;
  if (present(r.lnu_value_erg_s_hz)) return formatSci(r.lnu_value_erg_s_hz);
  if (present(r.lnu_range_low_erg_s_hz) && present(r.lnu_range_high_erg_s_hz)) {
    return `${formatSci(r.lnu_range_low_erg_s_hz)}–${formatSci(r.lnu_range_high_erg_s_hz)}`;
  }
  if (present(r.lnu_value_at_1kpc_erg_s_hz) || present(r.lnu_limit_at_1kpc_erg_s_hz)) {
    const v = r.lnu_limit_at_1kpc_erg_s_hz || r.lnu_value_at_1kpc_erg_s_hz;
    return `${prefix}${formatSci(v)}<span class="sub-val">at 1 kpc</span>`;
  }
  return '—';
}

function formatXrayLum(r) {
  if (r.availability === 'unavailable') return 'Unavailable';
  const prefix = r.censoring === 'upper_limit' ? '&lt; ' : r.censoring === 'lower_limit' ? '&gt; ' : '';
  if (present(r.at_adopted_value_erg_s)) return `${prefix}${formatSci(r.at_adopted_value_erg_s)}`;
  if (present(r.at_adopted_limit_erg_s)) return `&lt; ${formatSci(r.at_adopted_limit_erg_s)}`;
  if (present(r.at_adopted_range_low_erg_s) && present(r.at_adopted_range_high_erg_s)) {
    return `${formatSci(r.at_adopted_range_low_erg_s)}–${formatSci(r.at_adopted_range_high_erg_s)}`;
  }
  if (present(r.at_adopted_model_limit_low_erg_s) || present(r.at_adopted_model_limit_high_erg_s)) {
    return [r.at_adopted_model_limit_low_erg_s, r.at_adopted_model_limit_high_erg_s]
      .filter(present)
      .map((v) => `&lt; ${formatSci(v)}`)
      .join(' / ');
  }
  if (present(r.original_value)) {
    return `${prefix}${formatSci(r.original_value)}<span class="sub-val">${esc(r.published_distance_pc ? `at ${r.published_distance_pc} pc` : 'published')}</span>`;
  }
  return esc(r.original_text || '—');
}

function buildExternalLinks(sys) {
  const ra = sys.raJ2000 ?? sys.raIcrs;
  const dec = sys.decJ2000 ?? sys.decIcrs;
  const links = [];

  // SIMBAD (by coordinate or identifier)
  if (ra !== null && dec !== null) {
    const coordStr = `${ra.toFixed(5)} ${dec >= 0 ? '+' : ''}${dec.toFixed(5)}`;
    links.push({
      label: 'SIMBAD ↗',
      href: `https://simbad.cds.unistra.fr/simbad/sim-coo?Coord=${encodeURIComponent(coordStr)}&Radius=1&Radius.unit=arcmin`,
      title: 'Search SIMBAD within 1′ of J2000 position',
    });
  } else {
    links.push({
      label: 'SIMBAD ↗',
      href: `https://simbad.cds.unistra.fr/simbad/sim-id?Ident=${encodeURIComponent(sys.source_name)}`,
    });
  }

  if (present(sys.gaia_dr3_id)) {
    links.push({
      label: 'Gaia DR3 (VizieR) ↗',
      href: `https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I%2F355%2Fgaiadr3&Source=${encodeURIComponent(sys.gaia_dr3_id)}`,
    });
  }

  if (ra !== null && dec !== null) {
    links.push({
      label: 'Aladin Sky ↗',
      href: `https://aladin.cds.unistra.fr/AladinLite/?target=${encodeURIComponent(`${ra.toFixed(5)} ${dec.toFixed(5)}`)}&fov=0.15`,
      title: 'Open interactive sky cutout in Aladin Lite',
    });
  }

  links.push({
    label: 'NASA ADS ↗',
    href: `https://ui.adsabs.harvard.edu/search/q=${encodeURIComponent(`object:"${sys.source_name}"`)}`,
    title: 'Search NASA ADS for papers about this object',
  });

  return links.map((l) => `<a class="ext-pill" href="${esc(l.href)}" target="_blank" rel="noopener"${l.title ? ` title="${esc(l.title)}"` : ''}>${esc(l.label)}</a>`).join('');
}

function buildPhysicalParams(sys, summary = {}) {
  const items = [];
  const add = (label, val, note = '') => {
    if (!present(val)) return;
    items.push(`<div class="param-item"><div class="param-label">${esc(label)}</div><div class="param-val">${val}</div>${note ? `<div class="param-note">${esc(note)}</div>` : ''}</div>`);
  };

  if (sys.distancePc !== null) {
    const lo = numOrNull(sys.distance_lower_pc);
    const hi = numOrNull(sys.distance_upper_pc);
    const bounds = lo !== null && hi !== null ? `${formatCompactNumber(lo)}–${formatCompactNumber(hi)} pc` : '';
    const note = [bounds, prettyLabel(sys.distance_display_method || sys.distance_kind)].filter(Boolean).join(' · ');
    add('Adopted distance', `${formatCompactNumber(sys.distancePc)} pc`, note);
  }

  if (sys.porbH !== null) add('Orbital period (P_orb)', `${formatCompactNumber(sys.porbH)} h`, `${(sys.porbH * 60).toFixed(1)} min`);
  if (sys.pspinS !== null) add('WD spin period (P_spin)', `${formatCompactNumber(sys.pspinS)} s`, sys.pspinS >= 120 ? `${(sys.pspinS / 60).toFixed(2)} min` : '');
  if (sys.precS !== null) add('Radio recurrence (P_rec)', `${formatCompactNumber(sys.precS)} s`, sys.precS >= 120 ? `${(sys.precS / 60).toFixed(2)} min` : '');
  if (sys.pbeatS !== null) add('Spin–orbit beat period', `${formatCompactNumber(sys.pbeatS)} s`);

  if (present(summary.preferred_wd_mass_msun)) add('WD mass', `${formatCompactNumber(summary.preferred_wd_mass_msun)} M☉`);
  if (present(summary.preferred_wd_photospheric_teff_k)) add('WD photospheric T_eff', `${formatCompactNumber(summary.preferred_wd_photospheric_teff_k)} K`);
  if (present(sys.preferred_wd_polar_field_mg)) add('WD polar B-field', `${formatCompactNumber(sys.preferred_wd_polar_field_mg)} MG`);
  if (present(sys.preferred_wd_mean_photospheric_field_mg)) add('WD photospheric B-field', `${formatCompactNumber(sys.preferred_wd_mean_photospheric_field_mg)} MG`);
  if (present(sys.preferred_wd_local_emission_region_field_mg)) add('WD local emission B-field', `${formatCompactNumber(sys.preferred_wd_local_emission_region_field_mg)} MG`);
  if (present(sys.preferred_radio_emission_region_field_gauss)) add('Radio emission B-field', `${formatCompactNumber(sys.preferred_radio_emission_region_field_gauss)} G`);

  if (present(summary.preferred_companion_spectral_type)) add('Companion spectral type', esc(summary.preferred_companion_spectral_type));
  if (present(summary.preferred_companion_mass_msun)) add('Companion mass', `${formatCompactNumber(summary.preferred_companion_mass_msun)} M☉`);
  if (present(summary.preferred_companion_teff_k)) add('Companion T_eff', `${formatCompactNumber(summary.preferred_companion_teff_k)} K`);
  if (present(sys.gaia_dr3_id)) add('Gaia DR3 ID', esc(sys.gaia_dr3_id));

  return items.length ? `<div class="param-grid">${items.join('')}</div>` : '<p class="muted-sm">No adopted physical parameters listed.</p>';
}

export function renderRadioTable(records, refLinks, globalRefs, showAll = false) {
  if (!records.length) return '<p class="muted-sm">No normalized radio records available.</p>';
  const cons = records.filter((r) => r.recommended_group_representative === 'True');
  const shown = showAll || !cons.length ? records : cons;

  const rows = shown.map((r) => {
    const fStr = present(r.frequency_ghz)
      ? `${formatCompactNumber(r.frequency_ghz)} GHz`
      : present(r.frequency_low_ghz) && present(r.frequency_high_ghz)
        ? `${formatCompactNumber(r.frequency_low_ghz)}–${formatCompactNumber(r.frequency_high_ghz)} GHz`
        : '—';
    const refKey = r.primary_reference_key || splitList(r.reference_keys)[0];
    const ep = r.time_iso || r.epoch_text || r.original_epoch_or_state || '—';

    return `<tr id="science-radio-${esc(r.radio_record_id)}" tabindex="-1">
      <td class="mono">${fStr}</td>
      <td class="mono">${formatRadioFlux(r)}</td>
      <td>${esc(prettyLabel(r.publication_detection_status || 'unknown'))}</td>
      <td>${esc(r.rawdog_evidence_class || 'Unclassified')}</td>
      <td>${esc(prettyLabel(r.censoring || 'unknown'))}</td>
      <td class="mono">${formatRadioLnu(r)}</td>
      <td>${esc(ep.length > 42 ? ep.slice(0, 41) + '…' : ep)}</td>
      <td>${renderRefLink(refKey, refLinks, globalRefs)}</td>
    </tr>`;
  }).join('');

  return `<div class="mini-table-wrap"><table class="mini-table">
    <thead><tr><th>Freq</th><th>Flux / Peak</th><th>Publication status</th><th>Catalog evidence</th><th>Bound</th><th>Lν (erg s⁻¹ Hz⁻¹)</th><th>Epoch / State</th><th>Ref</th></tr></thead>
    <tbody>${rows}</tbody>
  </table></div>`;
}

function renderPolTable(records, refLinks, globalRefs, record) {
  const valid = records.filter((r) => r.availability !== 'unavailable');
  if (!valid.length) return '<p class="muted-sm">No radio polarization measurements recorded.</p>';
  const expanded = valid.slice(25).some(r => record === `science-pol-${r.record_id}`);
  const rows = (expanded ? valid : valid.slice(0, 25)).map((r) => {
    const prefix = r.censoring === 'upper_limit' ? '&lt; ' : r.censoring === 'lower_limit' ? '&gt; ' : '';
    const v = present(r.limit_value) ? r.limit_value : present(r.value) ? r.value : null;
    const valStr = v !== null
      ? `${prefix}${formatCompactNumber(v)} ${esc(formatUnit(r.unit === '1' ? '' : r.unit))}`.trim()
      : present(r.range_low) && present(r.range_high)
        ? `${formatCompactNumber(r.range_low)}–${formatCompactNumber(r.range_high)} ${esc(formatUnit(r.unit === '1' ? '' : r.unit))}`
        : esc(r.original_text || '—');
    const kind = [prettyLabel(r.observable), r.polarization_component, r.stokes_or_correlation].filter(Boolean).join(' · ');
    const fStr = present(r.frequency_reference_ghz) ? `${formatCompactNumber(r.frequency_reference_ghz)} GHz` : '—';
    const refKey = splitList(r.reference_keys)[0];
    return `<tr id="science-pol-${esc(r.record_id)}" tabindex="-1">
      <td>${esc(kind)}</td>
      <td class="mono">${valStr}</td>
      <td class="mono">${fStr}</td>
      <td>${esc(r.handedness || r.sign_representation || '—')}</td>
      <td>${renderRefLink(refKey, refLinks, globalRefs)}</td>
    </tr>`;
  }).join('');
  const extra = !expanded && valid.length > 25 ? `<p class="muted-sm">Showing 25 of ${valid.length} polarization records. Download full polarization CSV in Data &amp; Guide.</p>` : '';
  return `<div class="mini-table-wrap"><table class="mini-table">
    <thead><tr><th>Observable</th><th>Value</th><th>Freq</th><th>Sign / Hand</th><th>Ref</th></tr></thead>
    <tbody>${rows}</tbody>
  </table></div>${extra}`;
}

function renderXrayTable(records, refLinks, globalRefs, record) {
  const valid = records.filter((r) => r.availability !== 'unavailable' || record === `science-xray-${r.measurement_id}`);
  if (!valid.length) return '<p class="muted-sm">No X-ray luminosity records available.</p>';
  const rows = valid.map((r) => {
    const band = present(r.energy_low_kev) && present(r.energy_high_kev)
      ? `${formatCompactNumber(r.energy_low_kev)}–${formatCompactNumber(r.energy_high_kev)} keV`
      : prettyLabel(r.energy_type);
    const refKey = splitList(r.reference_keys)[0];
    const model = [r.spectral_model, prettyLabel(r.absorption_convention)].filter((x) => x && x !== 'Unknown' && x !== '—').join(' · ') || '—';
    return `<tr id="science-xray-${esc(r.measurement_id)}" tabindex="-1">
      <td class="mono">${formatXrayLum(r)}</td>
      <td class="mono">${esc(band)}</td>
      <td>${esc(model)}</td>
      <td>${renderRefLink(refKey, refLinks, globalRefs)}</td>
    </tr>`;
  }).join('');
  return `<div class="mini-table-wrap"><table class="mini-table">
    <thead><tr><th>L_X (erg s⁻¹)</th><th>Band</th><th>Model / Abs.</th><th>Ref</th></tr></thead>
    <tbody>${rows}</tbody>
  </table></div>`;
}

function renderXrayEvidence(records, refLinks, globalRefs) {
  const rows = records.map(r => {
    const errors = !present(r.error_minus) || !present(r.error_plus) ? ''
      : r.error_minus === r.error_plus ? ` ± ${formatSci(r.error_plus)}`
        : ` <span>+${formatSci(r.error_plus)} / −${formatSci(r.error_minus)}</span>`;
    return `<tr id="science-xray-${esc(r.measurement_id)}" tabindex="-1">
      <td>${esc(r.quantity)}<span class="sub-val">${esc(r.instrument)} · ${esc(r.epoch)}</span></td>
      <td class="mono">${r.normalization_distance_pc ? '≈ ' : ''}${formatSci(r.value)}${errors}<span class="sub-val">${esc(r.unit)}</span></td>
      <td>${esc(r.energy_band)}</td>
      <td>${esc([r.context, r.absorption].filter(Boolean).join(' · '))}</td>
      <td>${renderRefLink(r.reference_key, refLinks, globalRefs)}<span class="sub-val">${esc(r.evidence_location)}</span></td>
    </tr>`;
  }).join('');
  return `<p class="muted-sm">The XMM-Newton model fluxes fit one spectrum. The paper does not specify their integration band. The 1 kpc luminosity is a published normalization.</p>
    <div class="mini-table-wrap"><table class="mini-table">
      <thead><tr><th>Measurement</th><th>Value</th><th>Band</th><th>Context</th><th>Ref</th></tr></thead>
      <tbody>${rows}</tbody>
    </table></div>`;
}

export function createDrawer({ globalRefs, onCopy, onClose }) {
  const backdrop = document.getElementById('drawer-backdrop');
  const drawer = document.getElementById('source-drawer');
  const titleEl = document.getElementById('drawer-title');
  const badgesEl = document.getElementById('drawer-badges');
  const coordsEl = document.getElementById('drawer-coords-bar');
  const extEl = document.getElementById('drawer-external-links');
  const bodyEl = document.getElementById('drawer-body');
  const closeBtn = document.getElementById('drawer-close-btn');
  const shareBtn = document.getElementById('drawer-share-btn');

  let activeSystem = null;
  let openSeq = 0;

  function close() {
    if (drawer.hidden) return;
    drawer.hidden = true;
    backdrop.hidden = true;
    document.body.classList.remove('drawer-open');
    ++openSeq;
    activeSystem = null;
    if (onClose) onClose();
  }

  closeBtn.addEventListener('click', close);
  backdrop.addEventListener('click', close);
  shareBtn.addEventListener('click', () => {
    if (!activeSystem) return;
    const url = new URL(location.href);
    if (!url.hash.startsWith('#source=')) url.hash = 'source=' + encodeURIComponent(activeSystem.source_id);
    onCopy(url.href, 'Direct link copied');
  });

  async function open(sys, record = null) {
    const seq = ++openSeq;
    activeSystem = sys;
    drawer.hidden = false;
    backdrop.hidden = false;
    document.body.classList.add('drawer-open');

    titleEl.innerHTML = `${symbolMarkup(sys)} ${esc(sys.source_name)}`;
    const hostLabel = sys.white_dwarf_host_confidence === 'established' ? 'Established WD' : 'Inferred / proposed WD';
    const hostClass = sys.white_dwarf_host_confidence === 'established' ? 'pill-det' : 'pill-ul';
    badgesEl.innerHTML = `${classTagsHtml(sys)}<span class="mini-pill ${hostClass}">${esc(hostLabel)}</span>`;

    const j2000Ascii = formatCoordPairAscii(sys.raJ2000, sys.decJ2000, 2, 1);
    const j2000Display = `${formatRA(sys.raJ2000, 2)} ${formatDec(sys.decJ2000, 1)}`;
    const glgb = sys.gl !== null && sys.gb !== null ? `l=${sys.gl.toFixed(2)}°, b=${sys.gb.toFixed(2)}°` : '';
    coordsEl.innerHTML = `
      <span class="mono" title="FK5 J2000 equatorial position">J2000: <strong>${esc(j2000Display)}</strong></span>
      <button type="button" class="copy-mini" id="drawer-copy-j2000" title="Copy J2000 coordinates" aria-label="Copy J2000 coordinates">${COPY_SVG}</button>
      ${sys.raIcrs !== null ? `<span class="mono muted-sm" style="margin:0" title="ICRS decimal degrees">(${sys.raIcrs.toFixed(4)}°, ${sys.decIcrs.toFixed(4)}°)</span>` : ''}
      ${glgb ? `<span class="mono muted-sm" style="margin:0">${esc(glgb)}</span>` : ''}
    `;
    document.getElementById('drawer-copy-j2000')?.addEventListener('click', () => onCopy(j2000Ascii, 'J2000 coordinates copied'));

    extEl.innerHTML = buildExternalLinks(sys);
    bodyEl.innerHTML = '<p class="muted-sm">Loading measurements and references…</p>';
    closeBtn.focus();

    try {
      const { science, evidence, refLinks } = await loadSourceDetail(sys);
      if (seq !== openSeq) return;

      const aliases = (sys.aliases || []).filter((a) => a && a !== sys.source_name);
      const radioRecords = (science.radio || []).map((row) => ({
        ...science.radio_normalized?.[row.radio_record_id],
        ...row,
        image: science.image?.[row.radio_record_id],
      }));
      const consCount = radioRecords.filter((r) => r.recommended_group_representative === 'True').length;
      const hasExtraRadio = consCount > 0 && consCount < radioRecords.length;
      const polRecords = science.polarization || [];
      const xrayRecords = science.xray || [];
      const xrayEvidence = science.xray_evidence || [];
      const refs = evidence.references || [];
      const publicationCorrections = science.publication_corrections || [];
      const superseded = new Set(publicationCorrections.flatMap(correction =>
        correction.notes.flatMap(note => note.superseded_record_ids || [])));
      const publicationCorrectionsHtml = publicationCorrections.map(correction => `
        <div class="issue-card">
          <strong><a href="${esc(correction.url)}" target="_blank" rel="noopener">${esc(correction.citation)} ↗</a></strong>
          <p>${esc(correction.date)} · ${esc(correction.summary)}</p>
          <details class="compact-details">
            <summary>Impact on catalog records</summary>
            <ul>${correction.notes.map(note =>
              `<li><b>${esc(note.label)}.</b> ${esc(note.text)}</li>`).join('')}</ul>
          </details>
        </div>`).join('');
      const issues = evidence.issues || [];
      const measurements = evidence.measurements || [];
      const altDist = science.alternatives || [];

      const refsHtml = refs.length
        ? `<ol class="ref-list">${refs.map((r) => {
            const url = refUrl(r.key, refLinks, globalRefs, r);
            const arx = refLinks?.[r.key]?.arxiv_id ? ` · arXiv:${refLinks[r.key].arxiv_id}` : '';
            const title = r.short_citation || r.full_citation || '';
            return `<li><span class="ref-key">${url ? `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(r.key)} ↗</a>` : esc(r.key)}</span>${title ? ` — ${esc(title)}` : ''}${arx ? `<span class="ref-meta">${esc(arx)}</span>` : ''}</li>`;
          }).join('')}</ol>`
        : '<p class="muted-sm">No reference list bundled for this source.</p>';

      const issuesHtml = issues.length
        ? `<div><h4>Review notes &amp; open questions (${issues.length})</h4>${issues.map((iss) => `
            <div class="issue-card">
              <strong>${esc(iss.parameter || iss.issue_id)}</strong>
              ${iss.competing_evidence ? `<p>${esc(iss.competing_evidence)}</p>` : ''}
              ${iss.why_it_matters ? `<p><em>Impact:</em> ${esc(iss.why_it_matters)}</p>` : ''}
            </div>`).join('')}</div>`
        : '';

      const ledgerPreview = measurements.length
        ? `<details class="compact-details"><summary>Raw measurement ledger (${measurements.length} entries)</summary>
            <div class="mini-table-wrap" style="margin-top:.5rem"><table class="mini-table">
              <thead><tr><th>ID</th><th>Parameter</th><th>Value</th><th>Ref</th></tr></thead>
              <tbody>${measurements.slice(0, 40).map((m) => `<tr>
                <td class="mono">${esc(m.measurement_id)}</td>
                <td>${esc(m.parameter)}</td>
                <td class="mono">${esc(m.value_numeric || m.value_text || '—')} ${esc(m.unit || '')}${superseded.has(m.measurement_id) ? '<span class="sub-val">Superseded by author correction</span>' : ''}</td>
                <td>${renderRefLink(m.reference_key, refLinks, globalRefs)}</td>
              </tr>`).join('')}</tbody>
            </table></div>
            ${measurements.length > 40 ? `<p class="muted-sm">Showing first 40 of ${measurements.length}. Download the source JSON below for the full ledger.</p>` : ''}
          </details>`
        : '';

      bodyEl.innerHTML = `
        ${aliases.length ? `<p class="aliases-line"><strong>Also known as:</strong> ${esc(aliases.join(' · '))}</p>` : ''}

        <section class="drawer-section">
          <h3>Key Physical Parameters</h3>
          ${sys.magnetic_subclass_or_status ? `<p class="muted-sm">${esc(sys.magnetic_subclass_or_status)}</p>` : ''}
          ${buildPhysicalParams(sys, evidence.summary || {})}
        </section>

        <section class="drawer-section">
          <h3>
            <span>Radio Measurements (${radioRecords.length})</span>
            ${hasExtraRadio ? `<button type="button" class="link-btn" id="toggle-all-radio">Show all ${radioRecords.length} records (showing ${consCount} conservative)</button>` : ''}
          </h3>
          <div id="drawer-radio-wrap">${renderRadioTable(radioRecords, refLinks, globalRefs, false)}</div>
        </section>

        <section class="drawer-section">
          <h3>X-ray Measurements (${xrayRecords.filter((r) => r.availability !== 'unavailable').length + xrayEvidence.length})</h3>
          ${xrayEvidence.length ? renderXrayEvidence(xrayEvidence, refLinks, globalRefs) : ''}
          ${xrayEvidence.length && !xrayRecords.length ? '' : renderXrayTable(xrayRecords, refLinks, globalRefs, record)}
        </section>

        <section class="drawer-section">
          <h3>Radio Polarization (${polRecords.filter((r) => r.availability !== 'unavailable').length})</h3>
          ${renderPolTable(polRecords, refLinks, globalRefs, record)}
        </section>

        <section class="drawer-section">
          <h3>References (${refs.length + publicationCorrections.length})</h3>
          ${publicationCorrectionsHtml}
          ${refsHtml}
        </section>

        <details class="provenance-details">
          <summary>Deep provenance, review notes &amp; raw JSON (${measurements.length} ledger rows${issues.length ? ` · ${issues.length} notes` : ''})</summary>
          <div class="provenance-body">
            ${sys.coordMeta?.qualification ? `<p class="muted-sm"><strong>Coordinates:</strong> ${esc(sys.coordMeta.qualification)}</p>` : ''}
            ${altDist.length ? `<p class="muted-sm"><strong>Alternative distances recorded:</strong> ${altDist.length} record(s) in raw JSON.</p>` : ''}
            ${issuesHtml}
            ${ledgerPreview}
            <div style="display:flex;gap:.6rem;flex-wrap:wrap;align-items:center">
              <button type="button" class="btn btn-secondary btn-sm" id="download-source-json">Download source JSON</button>
              <a class="quiet-link" style="font-size:.8rem" href="https://github.com/PSR-Jake/rwdcat/issues/new?template=correction.yml&title=${encodeURIComponent(`Correction: ${sys.source_name}`)}" target="_blank" rel="noopener">Report an issue with this entry ↗</a>
            </div>
          </div>
        </details>
      `;

      let showingAllRadio = false;
      const toggleRadioBtn = document.getElementById('toggle-all-radio');
      toggleRadioBtn?.addEventListener('click', () => {
        showingAllRadio = !showingAllRadio;
        document.getElementById('drawer-radio-wrap').innerHTML = renderRadioTable(radioRecords, refLinks, globalRefs, showingAllRadio);
        toggleRadioBtn.textContent = showingAllRadio
          ? `Show ${consCount} conservative records`
          : `Show all ${radioRecords.length} records (showing ${consCount} conservative)`;
      });

      if (record) {
        if (!document.getElementById(record) && radioRecords.some(r => record === `science-radio-${r.radio_record_id}`)) toggleRadioBtn?.click();
        const row = document.getElementById(record);
        if (row && bodyEl.contains(row) && row.matches('tr[id^="science-"]')) {
          row.classList.add('record-target');
          row.focus({ preventScroll: true });
          row.scrollIntoView({ block: 'center' });
        } else {
          bodyEl.insertAdjacentHTML('afterbegin', `<p role="status">Record not found in this source sheet: ${esc(record)}.</p>`);
        }
      }

      document.getElementById('download-source-json')?.addEventListener('click', () => {
        const blob = new Blob([JSON.stringify({ system: sys, science, evidence }, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `RWDCat-${sys.source_name.replace(/[^a-zA-Z0-9._-]+/g, '_')}.json`;
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      });
    } catch (err) {
      if (seq !== openSeq) return;
      bodyEl.innerHTML = `<p class="muted-sm">Could not load detailed records (${esc(err.message)}).</p>`;
    }
  }

  return {
    open,
    close,
    isOpen: () => !drawer.hidden,
    currentId: () => activeSystem?.source_id || null,
  };
}

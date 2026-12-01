/* RAWDOG development explorers. Scientific values come from the versioned products. */
(() => {
'use strict';
const get = id => document.getElementById(id);
const e = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const list = value => String(value ?? '').split(';').map(s => s.trim()).filter(Boolean);
const present = value => value != null && value !== '';
const yes = value => value === 'True';
const number = value => present(value) && Number.isFinite(Number(value)) ? Number(value) : null;
const labels = {
  available: 'Available', unavailable: 'Unavailable', unknown: 'Unknown', unspecified: 'Unspecified',
  _missing: 'Unknown / unspecified', absolute: 'At preferred distance', normalized: 'Coefficient at 1 kpc',
  reference_normalization_only: 'Coefficient only at 1 kpc', continuum: 'Continuum / time-averaged',
  detection: 'Reported detection', non_detection: 'Reported non-detection', none: 'Uncensored',
  absorbed_observed: 'Absorbed / observed', existing_retained: 'Existing evaluation retained',
  band_limited: 'Finite energy band', image_peak_brightness: 'Image peak brightness',
  flux_density: 'Flux density', maximum_pulse: 'Maximum sampled pulse', legacy_band_unverified: 'Unverified legacy band',
  derived_nominal_center_plus_minus_half_bandwidth: 'Derived nominal endpoints',
  reported_range_unspecified_coverage: 'Reported range, coverage unspecified',
  nominal_center: 'Nominal center', posterior_quantiles: 'Posterior quantiles',
  reported_endpoints_or_offsets: 'Reported interval or offsets', gaussian: 'Gaussian',
  model_dependent_sed: 'Model-dependent SED', geometric_posterior: 'Geometric posterior',
  model_dependent: 'Model-dependent', posterior_inferred: 'Posterior estimate',
  eligible: 'Eligible', withheld: 'Withheld', ineligible: 'Ineligible',
  upper_limit: 'Upper limit', lower_limit: 'Lower limit',
  separate_flux_and_distance_only: 'Separate flux and distance terms',
  incomplete_uncertainty: 'Incomplete uncertainty information',
  conditional_censored_distance_only: 'Limit with distance sensitivity only',
  native_reported_flux_density: 'Reported source flux density',
  image_peak_point_source_interpretation: 'Image peak interpreted as point-source flux',
  cataclysmic_variable: 'Cataclysmic variable', magnetic_cv: 'Magnetic CV',
  white_dwarf_pulsar: 'White-dwarf pulsar', long_period_radio_transient: 'Long-period radio transient',
  long_period_transient: 'Long-period transient', inferred_or_proposed: 'Inferred or proposed', established: 'Established',
};
const label = value => labels[value] || (present(value) ? String(value).replaceAll('_',' ') : 'Unknown');
const normalized = value => String(value ?? '').normalize('NFKC').toLowerCase().replace(/[−‐‑‒–—]/g,'-').replace(/\s+/g,' ').trim();
const searchKey = value => normalized(value).replace(/\s/g,'');
const quantity = markup => `<span class="scientific-quantity">${markup}</span>`;
const minus = value => String(value).replace(/^-/, '−');
const num = (value, precision=4) => {
  const v = number(value);
  if(v === null) return '—';
  if(v !== 0 && (Math.abs(v) >= 1e4 || Math.abs(v) < 0.001)){
    const [mantissa, exponent] = v.toExponential(precision-1).split('e');
    return quantity(`${minus(Number(mantissa))} × 10<sup>${minus(Number(exponent))}</sup>`);
  }
  return minus(Number(v.toPrecision(precision)));
};
const sub = text => present(text) ? `<span class="subtext">${e(text)}</span>` : '';
const join = values => values.filter(present).join(' · ');
const metric = (value, low, high, limit, censoring, empty='—') => {
  if(present(limit)) return quantity((censoring==='lower_limit' ? '&gt; ' : '&lt; ')+num(limit));
  if(present(low) && present(high)) return `${num(low)} – ${num(high)}`;
  return present(value) ? num(value) : empty;
};
const radioLum = (r,quantity,at1kpc=false) => {
  const suffix = (at1kpc?'_at_1kpc':'')+(quantity==='lnu'?'_erg_s_hz':'_erg_s');
  return metric(...['value','range_low','range_high','limit'].map(shape=>r[quantity+'_'+shape+suffix]),r.censoring);
};
const xLum = r => {
  if(present(r.at_adopted_model_limit_low_erg_s) || present(r.at_adopted_model_limit_high_erg_s))
    return [r.at_adopted_model_limit_low_erg_s,r.at_adopted_model_limit_high_erg_s].filter(present)
      .map(v=>quantity('&lt; '+num(v))).join(' or ')+sub('Model-dependent limits');
  return metric(r.at_adopted_value_erg_s,r.at_adopted_range_low_erg_s,r.at_adopted_range_high_erg_s,r.at_adopted_limit_erg_s,r.censoring);
};
const unit = value => String(value||'').replaceAll('uJy','µJy').replaceAll('beam-1','beam⁻¹')
  .replaceAll('s-1','s⁻¹').replaceAll('cm-2','cm⁻²').replaceAll('Hz-1','Hz⁻¹');
const printUnit = value => present(value) ? quantity(e(unit(value))) : '';
const fieldLabels = {
  flux_value_erg_cm2_s:'Model flux (erg cm⁻² s⁻¹)',
  flux_limit_erg_cm2_s:'Model flux limit (erg cm⁻² s⁻¹)',
  method:'Derivation method',
  epoch_or_state:'Observing epoch or emission state', epoch_text:'Observing context',
  time_iso:'Observer date (ISO)', time_mjd:'Modified Julian date (MJD)',
  integration_s:'Integration time (s)', time_resolution_s:'Time resolution (s)', event_count:'Sampled events',
  distance_pc:'Distance (pc)', preferred_distance_pc:'Preferred distance (pc)',
  distance_lower_pc:'Distance lower endpoint (pc)', distance_upper_pc:'Distance upper endpoint (pc)',
  original_evaluation_distance_pc:'Original evaluation distance (pc)',
  normalization_distance_pc:'Normalization reference distance (pc)',
  normalization_exponent:'Distance-scaling exponent',
  shared_input_parent_measurement_id:'Shared-input reference measurement',
  observation_group_id:'Shared observing context ID',
  equivalence_group_id:'Equivalent-measurement group ID',
  independence_status:'Input-independence qualification',
  relationship_role:'Relationship to other records',
  uncertainty_status:'Uncertainty coverage', flux_uncertainty_convention:'Flux uncertainty convention',
  distance_uncertainty_convention:'Distance uncertainty convention', censoring:'Censoring',
  eligibility_status:'Luminosity calculation eligibility', eligibility_reason:'Reason for withholding a result',
  rawdog_evidence_class:'RAWDOG evidence classification', publication_detection_status:'Publication-reported detection',
  publication_significance:'Publication-reported significance', publication_significance_definition:'Significance definition',
};
const fieldTitle = key => {
  if(fieldLabels[key])return fieldLabels[key];
  const term=key.includes('distance_only_')?'Distance-only':key.includes('flux_only_')?'Flux-only':'';
  if(term){
   const end=/_(lower|upper|minus|plus)_erg/.exec(key)?.[1];
   const shape=key.includes('_limit_')?' limit':key.includes('_range_low_')?' lower range endpoint':key.includes('_range_high_')?' upper range endpoint':' luminosity';
   const kind=key.startsWith('nu_lnu_')?'νLν':key.startsWith('lnu_')?'Lν':'X-ray';
   return `${term} ${kind}${shape} ${end||''} ${term==='Flux-only'?'uncertainty':'endpoint'} (${key.endsWith('_hz')?'erg s⁻¹ Hz⁻¹':'erg s⁻¹'})`;
  }
  const readable=label(key).replace(/\biso\b/g,'ISO').replace(/\bmjd\b/g,'MJD');
  return readable[0].toUpperCase()+readable.slice(1);
};
const valueLabels = {direct_isotropic_equivalent_4pi_d_squared_fx:'Direct isotropic-equivalent calculation (4πd²Fₓ)',
  existing_phase_b_flux_route:'Existing flux-based evaluation',
  lower_limit:'Lower limit', upper_limit:'Upper limit', none:'Uncensored',
  repeated_representation:'Repeated representation', known_equivalence:'Known equivalent evidence',
};
const referenceKeys = r => list(r.reference_keys);
const primary = r => r.primary_reference_key || referenceKeys(r)[0];
const store = new Map();
const requests = new Map();
const cache = key => {
  if(!requests.has(key)){
    requests.set(key,fetch('assets/phase-d-v1/'+key).then(response=>{
      if(!response.ok) throw new Error('Catalog file unavailable');
      return response.json();
    }).catch(error=>{requests.delete(key);throw error;}));
  }
  return requests.get(key);
};
const views = {
  systems: {title:'System Explorer', hash:'#catalog', file:'rawdog_systems_core.csv', key:'source_id', noun:'systems'},
  radio: {title:'Radio Explorer', hash:'#radio-explorer', file:'radio_luminosities.csv', key:'product_id', noun:'radio records'},
  polarization: {title:'Radio Explorer', hash:'#radio-explorer', file:'polarization_measurements.csv', key:'record_id', noun:'polarization records', phase:'b'},
  xray: {title:'X-ray Explorer', hash:'#xray-explorer', file:'xray_luminosities.csv', key:'measurement_id', noun:'X-ray records'},
  'xray-direct': {title:'X-ray Explorer', hash:'#xray-explorer', file:'xray_direct_flux_view.csv', key:'product_id', noun:'direct flux routes', phase:'d'},
};
const legacy = new URLSearchParams(location.search).get('phase-b')==='1' ||
  new URLSearchParams(location.search).get('catalog')==='v1.0.4';
const navMode = key => key==='polarization'?'radio':key==='xray-direct'?'xray':key;
const form = get('scientific-filters');
const count = get('scientific-count');
const exportButton = get('scientific-export');
const resultTable = get('scientific-table');
let index, sources = new Map(), mode='systems', results=[], plotTokens=null, legacyFilters=false, loadId=0;

function reference(key){
  if(!present(key)) return '—';
  const url = index?.references[key];
  return /^https?:\/\//i.test(url||'') ? `<a href="${e(url)}" rel="noopener" target="_blank">${e(key)}</a>` : e(key);
}
const references = keys => list(keys).map(reference).join(', ') || '—';
const sourceURL = (id,section='') => '#source='+encodeURIComponent(id)+(section?'&record='+encodeURIComponent(section):'');
const sourceLink = (id,text,section='') => `<a class="scientific-link" href="${sourceURL(id,section)}">${e(text||sources.get(id)?.source_name||id)}</a>`;
const recordSection = (kind,id) => 'science-'+kind+'-'+id;
const rowRecord = r => r.radio_record_id || r.record_id || r.measurement_id || r.flux_measurement_id;
const detailsLink = (r,kind) => sourceLink(r.source_id,rowRecord(r),recordSection(kind,rowRecord(r)));
const observationLink = id => present(id) ? `<button class="evidence-link" data-jump-target="observation-${e(id)}" type="button">Historical observation ${e(id)}</button>` : '';
const evidence = keys => list(keys).map(key=>`<button type="button" class="evidence-link" data-measurement="${e(key)}">Evidence ${e(key)}</button>`).join(' ');
function distanceProvenance(bundle, id){
 const row = [bundle.adopted_distance,...bundle.distance_evidence].find(entry=>entry.distance_measurement_id===id);
 const keys = row?.distance_reference_keys;
 return evidence(id)+(keys?' · '+references(keys):'');
}
function namedFields(record,keys){
 if(!record)return '';
 return `<dl class="raw-fields science-fields">${keys.filter(key=>present(record[key])).map(key=>{
  const raw=record[key], formatted=/(_erg_(s|cm2_s)(?:_hz)?|_pc|_ghz|_kev|_ujy|_s|_deg)$/.test(key)&&number(raw)!==null;
  const value=formatted?num(raw,5):e(valueLabels[raw]||(/^[a-z][a-z_]+$/.test(raw)?label(raw):raw));
  return `<dt title="${e(key)}">${e(fieldTitle(key))}</dt><dd>${value}</dd>`;
 }).join('')}</dl>`;
}
const keyFields = (record,pattern) => Object.keys(record).filter(k=>pattern.test(k));
const detail = (title,body,id='') => `<details class="record science-record"${id?` id="${e(id)}"`:''}><summary>${title}</summary><div class="science-record-body">${body}</div></details>`;
const section = (id,title,body) => `<h3 id="${id}" tabindex="-1">${title}</h3>${body}`;
const noEvidence = message => `<p class="muted">${message}</p>`;

function frequency(r){
  const ref = present(r.frequency_ghz) ? num(r.frequency_ghz,5)+' GHz' : 'Unknown reference';
  const band = present(r.frequency_low_ghz) && present(r.frequency_high_ghz)
    ? `${num(r.frequency_low_ghz)}–${num(r.frequency_high_ghz)} GHz · ${e(label(r.frequency_bounds_type))}` : '';
  return ref+sub(r.frequency_reference_type?label(r.frequency_reference_type):'')+(band?`<span class="subtext">${band}</span>`:'');
}
function radioFlux(r){
  const im = r.image;
  if(im && Object.keys(im).length){
    const brightness = metric(im.image_value_ujy_beam,im.image_range_low_ujy_beam,im.image_range_high_ujy_beam,im.image_limit_ujy_beam,r.censoring);
    return brightness+(brightness==='—'?'':' '+printUnit(im.image_unit))+sub(label(im.conversion_status));
  }
  if(present(r.value) || present(r.range_low) || present(r.limit_value))
    return metric(r.value,r.range_low,r.range_high,r.limit_value,r.censoring)+' '+printUnit(r.unit);
  return metric(r.flux_value_ujy,r.flux_range_low_ujy,r.flux_range_high_ujy,r.flux_limit_ujy,r.censoring);
}
const publicationStatus = r => present(r.publication_detection_status) && r.publication_detection_status!=='unknown'
  ? label(r.publication_detection_status) : 'Unknown';
const radioStatus = r =>
  `<span>Publication · ${e(publicationStatus(r))}</span>`+
  sub(r.rawdog_evidence_class?`RAWDOG · ${r.rawdog_evidence_class}`:'RAWDOG · Unclassified')+
  sub(join([r.censoring!=='none'?label(r.censoring):'',`Luminosity · ${label(r.eligibility_status)}`]));
function radioEvidence(r,original){
 const paper=original?.publication_significance?
   `${num(original.publication_significance)}${original.publication_significance_qualifier?' · '+e(original.publication_significance_qualifier):''}`:
   'Unavailable in the normalized record';
 const ratio=original?.flux_to_uncertainty_ratio ?
   `${num(original.flux_to_uncertainty_ratio)} · ${e(original.ratio_basis)}`:'Unavailable for this record';
 return `<dl class="raw-fields science-fields">
   <dt>Publication-reported detection</dt><dd>${e(publicationStatus(r))}</dd>
   <dt>Publication-reported significance</dt><dd>${paper}${sub(original?.publication_significance_definition)}</dd>
   <dt>RAWDOG evidence classification</dt><dd>${e(r.rawdog_evidence_class||'Unclassified')}</dd>
   <dt>Derived flux-to-uncertainty ratio</dt><dd>${ratio}</dd>
   <dt>Luminosity calculation eligibility</dt><dd>${e(label(r.eligibility_status))}</dd>
 </dl>`;
}
function distanceCell(r){
  if(!present(r.preferred_distance_pc))return 'Unavailable';
  const convention = r.distance_uncertainty_convention || '';
  const bounds = r.distance_uncertainty_representation==='posterior_quantiles' && /p16.+p84/i.test(convention) && present(r.distance_lower_pc) && present(r.distance_upper_pc) ?
    `${num(r.distance_lower_pc)}–${num(r.distance_upper_pc)} pc (p16–p84)` :
    present(r.distance_lower_pc)&&present(r.distance_upper_pc) ?
      `${num(r.distance_lower_pc)}–${num(r.distance_upper_pc)} pc (reported endpoints)` : '';
  return num(r.preferred_distance_pc,5)+' pc'+sub(join([bounds,r.distance_kind?label(r.distance_display_method||r.distance_kind):'']));
}
const epoch = r => r.time_qualification ? 'Date / MJD conflict' : r.time_iso || r.epoch_text || r.original_epoch_or_state || r.epoch_or_state || 'Unknown';
const xBand = r => present(r.energy_low_kev)&&present(r.energy_high_kev)
  ? `${num(r.energy_low_kev)}–${num(r.energy_high_kev)} keV` : e(label(r.energy_type));
function originalX(r){
  if(r.availability==='unavailable')return 'Unavailable';
  const distance = r.published_distance_pc || r.normalization_distance_pc;
  const bound = r.censoring==='upper_limit'?(r.original_upper_bound||r.original_value) :
    r.censoring==='lower_limit'?(r.original_lower_bound||r.original_value):null;
  const published = present(bound) ? metric(null,null,null,bound,r.censoring) :
    present(r.original_value) ? (number(r.original_value)===null?e(r.original_value):num(r.original_value)) : present(r.original_text)?e(r.original_text):
    metric(null,r.original_lower_bound,r.original_upper_bound,null,r.censoring);
  return published+sub(join([unit(r.original_unit),r.original_limit_type,
    distance?`Published d = ${Number(distance)} pc`:'',r.existing_distance_input_pc?`Existing input d = ${Number(r.existing_distance_input_pc)} pc`:'']));
}

function systemCells(r,extended){
  const common = [
    sourceLink(r.source_id)+sub(label(r.white_dwarf_host_confidence)+' WD host'), list(r.classification_labels).map(label).map(e).join('<br>')+sub(r.magnetic_subclass_or_status),
    distanceCell(r), num(r.preferred_orbital_period_h), num(r.preferred_wd_spin_period_s),
    num(r.preferred_radio_recurrence_period_s),
    join([yes(r.has_radio_data)?'Radio':'',yes(r.has_xray_data)?'X-ray':''])||'—',
  ];
  const fields=[r.preferred_wd_mean_photospheric_field_mg,r.preferred_wd_polar_field_mg,
    r.preferred_wd_local_emission_region_field_mg,r.preferred_radio_emission_region_field_gauss];
  return extended ? common.concat([
    `${num(r.ra_deg,6)}, ${num(r.dec_deg,6)}`+sub(join([r.coordinate_frame,r.coordinate_equinox,r.coordinate_epoch])),
    num(r.preferred_ip_beat_period_s), fields.map((v,i)=>present(v)?num(v)+' '+['MG photospheric','MG polar','MG local WD','G radio region'][i]:'').filter(Boolean).join('<br>')||'—',
    e(r.gaia_dr3_id||'—'),
  ]) : common;
}
const radioCells = r => [
  sourceLink(r.source_id)+'<br>'+detailsLink(r,'radio'),frequency(r),
  e(label(r.observable))+sub(join([label(r.statistic),label(r.scope)])),
  radioFlux(r),radioStatus(r),radioLum(r,'lnu'),radioLum(r,'nu_lnu'),
  radioLum(r,'lnu',true)+(radioLum(r,'nu_lnu',true)==='—'?'':`<span class="subtext">νLν ${radioLum(r,'nu_lnu',true)} erg s⁻¹</span>`),
  `<span class="epoch-preview" title="${e(r.epoch_text||epoch(r))}">${e(epoch(r))}</span>`,reference(primary(r)),
];
const polCells = r => [
 sourceLink(r.source_id)+'<br>'+detailsLink(r,'pol'),e(label(r.observable))+sub(r.stokes_or_correlation),
 metric(r.value,r.range_low,r.range_high,r.limit_value,r.censoring)+' '+printUnit(r.unit),
 e(join([label(r.sign_representation),r.handedness?label(r.handedness):''])),
 e(label(r.censoring))+sub(label(r.availability)),num(r.frequency_reference_ghz),
 e(epoch(r)),reference(primary(r)),
];
const xrayCells = r => [
 sourceLink(r.source_id)+'<br>'+detailsLink(r,'xray'),originalX(r),
 xLum(r)+sub(label(r.rescaling_status)),xBand(r),e(label(r.absorption_convention)),
 e(join([r.spectral_model,r.component]))||'—',
 e(label(r.availability==='unavailable'?'unavailable':r.censoring!=='none'?r.censoring:r.record_kind)),
 e(epoch(r)),reference(primary(r)),
];
const directCells = r => [
 sourceLink(r.source_id)+'<br>'+detailsLink(r,'direct'),metric(r.value_erg_s,null,null,r.limit_erg_s,r.censoring),
 num(r.distance_pc),xBand(r),e(label(r.absorption_convention)),e(r.spectral_model),e(label(r.censoring)),
 e(epoch(r)),reference(primary(r)),
];
const schemas = {
  systems:[['System / WD host','Class and subtype','Preferred distance','Orbital (h)','WD spin (s)','Recurrence (s)','Data'],
           ['RA, Dec (deg)','Beat (s)','Magnetic fields','Gaia DR3 ID']],
  radio:[['System / record','Frequency reference / band','Observable / statistic / scope','Flux density or brightness',
           'Evidence / censoring','Lν (erg s⁻¹ Hz⁻¹)','νLν (erg s⁻¹)','1 kpc Lν coefficient (erg s⁻¹ Hz⁻¹)','Epoch','Reference']],
  polarization:[['System / record','Polarization quantity','Reported value','Sign / handedness','Censoring / availability','Reference (GHz)','Epoch','Reference']],
  xray:[['System / record','Original luminosity / distance','At preferred distance (erg s⁻¹)','Energy band','Absorption','Model / component','Record type','Epoch / state','Reference']],
  'xray-direct':[['System / flux input','Direct Lₓ (erg s⁻¹)','Distance (pc)','Energy band','Absorption','Spectral model','Censoring','Epoch / state','Reference']],
};
const cells = {systems:systemCells,radio:radioCells,polarization:polCells,xray:xrayCells,'xray-direct':directCells};

function select(id,caption,options,defaultLabel='Any'){
 const choices = options.map(item=>Array.isArray(item)?item:[item,label(item)]);
 return `<label>${caption}<select name="${id}" id="explorer-${id}">${defaultLabel?'<option value="">'+e(defaultLabel)+'</option>':''}${choices.map(([key,text])=>`<option value="${e(key)}">${e(text)}</option>`).join('')}</select></label>`;
}
const field = (id,caption,type='text',attrs='') => `<label>${caption}<input type="${type}" name="${id}" id="${id==='query'?'scientific-search':'explorer-'+id}" ${attrs}></label>`;
const numericField = (id,caption) => field(id,caption,'number','step="any" min="0" inputmode="decimal"');
const options = (rows,key) => [...new Set(rows.map(r=>r[key]).filter(present))].sort((a,b)=>label(a).localeCompare(label(b)));
const truth = [['yes','Available'],['no','Unavailable']];
const choices = key => options(store.get(mode),key);
const byClass = () => select('class','System class',[...new Set(index.systems.flatMap(r=>list(r.classification_labels)))].sort());
const sorts = [
 ['source','System name'],['frequency','Reference frequency (numeric)'],
 ['absolute','Absolute Lν · uncensored scalars'],['coefficient','1 kpc Lν · uncensored scalars'],
];
function systemForm(){
 return {
   basic: byClass()+select('host','WD-host confidence',choices('white_dwarf_host_confidence'))+
          select('distance','Preferred distance',truth),
   advanced: field('subtype','Subtype contains')+numericField('dmin','Minimum distance (pc)')+numericField('dmax','Maximum distance (pc)')+
       select('radio','Radio availability',truth)+select('xray','X-ray availability',truth)+select('absolute','Absolute radio luminosity',truth)+
       select('upper','Radio upper limits',truth)+select('period','Timing field',[['orbital','Orbital'],['spin','WD spin'],['beat','Beat'],['recurrence','Radio recurrence']])+
       select('magnetic','Magnetic field',truth)+select('sort','Sort by',[['source','System name'],['distance','Preferred distance (numeric)']],null)+
       '<label class="scientific-check"><input name="extended" type="checkbox"> Additional core columns</label>',
 };
}
const frequencyMode = (includeBands=true) => select('frequencyMode','Frequency match',[
 ['reference','Reference frequency'],['unknownReference','Unknown reference frequency'],
 ...(includeBands?[['band','Reported or nominal band overlap'],['bandAll','Band overlap including unverified bounds'],
 ['unknownBand','Unknown band bounds']]:[]),
],null);
function radioForm(){
 return {
  basic: select('selection','Measurement selection',[['conservative','Conservative measurement selection'],['all','Full radio evaluation view']],null)+
    select('emission','Emission category',choices('emission_category')),
  frequency: frequencyMode()+`<fieldset class="frequency-bounds"><legend>Frequency range (GHz)</legend><div>
    ${numericField('fmin','Minimum')}${numericField('fmax','Maximum')}
  </div></fieldset>`,
  advanced: byClass()+select('observable','Observable',choices('observable'))+select('statistic','Statistic',choices('statistic'))+
    select('publication','Publication detection status',choices('publication_detection_status'))+
    select('evidence','RAWDOG evidence class',[['_missing','Unclassified'],...choices('rawdog_evidence_class')])+
    select('censor','Censoring',choices('censoring'))+select('luminosity','Luminosity availability',['absolute','normalized','unavailable'])+
    select('image','Image conversion',[['_none','No image assessment'],['eligible','Eligible'],['withheld','Withheld'],['ineligible','Ineligible']])+
    select('polarization','Linked polarization',[['_any','Any linked kind'],['_none','No established link'],
      ...[...new Set(store.get(mode).flatMap(r=>r.polarization_kinds))].sort()])+
    select('program','Primary programme',[['_missing','Unmapped'],...Object.values(index.programs).map(p=>[p.program_id,`${p.references} · ${p.facility}`])])+
    select('sort','Sort by',sorts,null)+select('direction','Direction',[['asc','Ascending'],['desc','Descending']],null),
 };
}
function polarizationForm(){
 return {
   basic: byClass()+select('observable','Polarization quantity',choices('observable'))+select('censor','Censoring',choices('censoring')),
   advanced: select('sign','Sign representation',choices('sign_representation'))+select('availability','Availability',choices('availability'))+
     frequencyMode(false)+
     numericField('fmin','Minimum reference (GHz)')+numericField('fmax','Maximum reference (GHz)'),
 };
}
function xrayForm(){
 const direct=mode==='xray-direct';
 return {
   basic: byClass()+(!direct?select('band','Band type',choices('energy_type')):'')+
     select('absorption','Absorption convention',choices('absorption_convention')),
   advanced: numericField('emin','Minimum energy (keV)')+numericField('emax','Maximum energy (keV)')+field('model','Model / component contains')+
     select('shape','Record type',[['detection','Reported scalar luminosity / flux'],['upper_limit','Upper limit'],
       ['lower_limit','Lower limit'],['interval','Numerical interval'],['distance_normalization','Conditional distance normalization'],['unavailable','Unavailable']])+
     select('distance','Preferred distance',truth)+(!direct?
     select('evaluated','Evaluated at preferred distance',truth)+select('rescaling','Rescaling status',choices('rescaling_status')):''),
 };
}
function saveForm(){
 if(!form.elements.query)return;
 const f=Object.fromEntries(new FormData(form));
 f.advanced=form.querySelector('details').open;
 locals.set(mode,f);
}
const locals=new Map();
function renderForm(){
 const inputs = {systems:systemForm,radio:radioForm,polarization:polarizationForm,xray:xrayForm,'xray-direct':xrayForm}[mode]();
 const kinds = navMode(mode)==='radio' ? select('view','Record view',[['radio','Intensity and luminosity'],['polarization','Polarization evidence']],null) :
   navMode(mode)==='xray' ? select('view','Derivation view',[['xray','Published and distance-evaluated'],['xray-direct','Direct flux-based routes']],null) : '';
 form.dataset.view=mode;
 form.innerHTML = `<div class="scientific-basic">${field('query','Search name, alias, Gaia ID or record ID','search','placeholder="e.g. AR Sco or M06052" autocomplete="off"')}${kinds}${inputs.basic}</div>
 ${inputs.frequency?`<div class="scientific-frequency">${inputs.frequency}</div>`:''}
 <details class="scientific-advanced"><summary>Additional scientific filters</summary><div class="scientific-grid">${inputs.advanced}</div></details>
 <button class="scientific-reset" type="reset">Reset filters</button>`;
 if(kinds)form.elements.view.value=mode;
 const saved=locals.get(mode);
 if(saved){
  for(const [key,value] of Object.entries(saved)){
    const input=form.elements.namedItem(key);
    if(!input || key==='view')continue;
    if(input.type==='checkbox')input.checked=value==='on';else input.value=value;
  }
  form.querySelector('details').open=saved.advanced;
 }
}
const choose = (filter,value) => !filter || filter==='_missing' && !present(value) || filter===value;
const check = (filter,value) => !filter || (filter==='yes') === Boolean(value);
const within = (value,min,max) => min===null && max===null || value!==null && (min===null||value>=min) && (max===null||value<=max);
const overlap = (low,high,min,max) => min===null && max===null || low!==null && high!==null && (min===null||high>=min) && (max===null||low<=max);
function matchesFrequency(r,f){
 const ref=number(r.frequency_ghz??r.frequency_reference_ghz);
 const low=number(r.frequency_low_ghz),high=number(r.frequency_high_ghz);
 if(f.frequencyMode==='unknownReference')return ref===null;
 if(f.frequencyMode==='unknownBand')return low===null||high===null;
 if(f.frequencyMode==='band'||f.frequencyMode==='bandAll')return low!==null&&high!==null&&
   (f.frequencyMode==='bandAll'||r.frequency_bounds_type!=='legacy_band_unverified')&&overlap(low,high,number(f.fmin),number(f.fmax));
 return within(ref,number(f.fmin),number(f.fmax));
}
function matches(r,f){
 const s=sources.get(r.source_id), key=searchKey(f.query);
 if(key && ![...s.names,rowRecord(r),r.observation_id,r.product_id,...referenceKeys(r)].some(val=>searchKey(val).includes(key)))return false;
 if(f.class&&!list(s.classification_labels).includes(f.class))return false;
 if(mode==='systems')return choose(f.host,r.white_dwarf_host_confidence)&&check(f.distance,present(r.preferred_distance_pc))&&
   normalized(r.magnetic_subclass_or_status).includes(normalized(f.subtype))&&within(number(r.preferred_distance_pc),number(f.dmin),number(f.dmax))&&
   check(f.radio,yes(r.has_radio_data))&&check(f.xray,yes(r.has_xray_data))&&check(f.absolute,yes(r.has_absolute_radio_luminosity))&&
   check(f.upper,yes(r.has_radio_upper_limit))&&(!f.period||present(r[{orbital:'preferred_orbital_period_h',spin:'preferred_wd_spin_period_s',
   beat:'preferred_ip_beat_period_s',recurrence:'preferred_radio_recurrence_period_s'}[f.period]]))&&
   check(f.magnetic,Object.keys(r).some(k=>k.startsWith('preferred_')&&k.includes('_field_')&&present(r[k])));
 if(mode==='radio')return (f.selection!=='conservative'||yes(r.recommended_group_representative))&&matchesFrequency(r,f)&&
   choose(f.observable,r.observable)&&choose(f.statistic,r.statistic)&&choose(f.emission,r.emission_category)&&choose(f.publication,r.publication_detection_status)&&
   choose(f.evidence,r.rawdog_evidence_class)&&choose(f.censor,r.censoring)&&choose(f.program,r.program_id)&&
   choose(f.luminosity,r.eligibility_status==='eligible'?(r.distance_role==='preferred'?'absolute':'normalized'):'unavailable')&&
   choose(f.image,r.image?.conversion_status||'_none')&&(!f.polarization||
     (f.polarization==='_none'?!r.polarization_kinds.length:f.polarization==='_any'?r.polarization_kinds.length:r.polarization_kinds.includes(f.polarization)));
 if(mode==='polarization')return matchesFrequency(r,f)&&choose(f.observable,r.observable)&&choose(f.censor,r.censoring)&&
   choose(f.availability,r.availability)&&choose(f.sign,r.sign_representation);
 const eligible=['rescaled','existing_retained'].includes(r.rescaling_status);
 const shape = r.availability==='unavailable'?'unavailable':r.censoring!=='none'?r.censoring:
   r.record_kind==='scalar'||mode==='xray-direct'?'detection':r.record_kind;
 return choose(f.band,r.energy_type)&&choose(f.absorption,r.absorption_convention)&&choose(f.shape,shape)&&
    choose(f.rescaling,r.rescaling_status)&&check(f.evaluated,eligible)&&check(f.distance,present(s.preferred_distance_pc))&&
    normalized(join([r.spectral_model,r.component])).includes(normalized(f.model))&&overlap(number(r.energy_low_kev),number(r.energy_high_kev),number(f.emin),number(f.emax));
}
function sortNumber(r,key){
 if(key==='frequency')return number(r.frequency_ghz);
 if(key==='distance')return number(r.preferred_distance_pc);
 if(r.censoring!=='none'||present(r.lnu_range_low_erg_s_hz)||present(r.lnu_range_low_at_1kpc_erg_s_hz))return null;
 return number(r[key==='absolute'?'lnu_value_erg_s_hz':'lnu_value_at_1kpc_erg_s_hz']);
}
function sortRows(rows,f){
 const direction=f.direction==='desc'?-1:1;
 rows.sort((a,b)=>{
  if(f.sort&&f.sort!=='source'){
   const av=sortNumber(a,f.sort),bv=sortNumber(b,f.sort);
   if(av!==bv)return av===null?1:bv===null?-1:direction*(av-bv);
  }
  const names=sources.get(a.source_id).source_name.localeCompare(sources.get(b.source_id).source_name);
  return direction*(names||String(rowRecord(a)||'').localeCompare(String(rowRecord(b)||''),undefined,{numeric:true}));
 });
 return rows;
}
function notes(f){
 if(mode==='radio'&&f.selection==='conservative') return 'The conservative selection reduces known repeated representations and shared contexts. Independent exposures, homogeneous detections and statistical completeness require separate evidence.';
 if(mode==='radio')return 'Bandwidths and nominal band endpoints do not establish usable coverage. Lν is spectral luminosity; νLν is the value scaled by reference frequency. Limits, intervals and 1 kpc coefficients retain their own columns and flags.';
 if(mode==='polarization')return 'Different polarization observables and handedness conventions are reported separately. Radio intensity rows link polarization only through a shared evidence identifier.';
 if(mode==='xray'||mode==='xray-direct')return 'Bands, absorption conventions, model components and limits remain as reported. Related luminosity and direct flux routes can share one exposure.';
 return 'One row per member system. Distances use the Phase C adopted policy. Open a system for alternatives, method and original evidence.';
}
function rangeError(f){
 return [['dmin','dmax'],['fmin','fmax'],['emin','emax']].some(([min,max])=>number(f[min])!==null&&number(f[max])!==null&&number(f[min])>number(f[max]));
}
function render(){
 const rows=store.get(mode);
 if(!rows)return;
 const f=Object.fromEntries(new FormData(form));
 const invalid=rangeError(f)||[...form.querySelectorAll('input[type="number"]')].some(input=>!input.validity.valid);
 results=invalid?[]:sortRows(rows.filter(r=>matches(r,f)),f);
 resultTable.dataset.view=mode;
 get('selection-qualifiers').hidden=mode!=='radio'||f.selection!=='conservative';
 const cfg=views[mode], extended=f.extended==='on', columns=schemas[mode].slice(0,extended?2:1).flat();
 resultTable.tHead.innerHTML='<tr>'+columns.map(c=>{
   const parts=/^(.+) \(([^)]+)\)$/.exec(c);
   return parts ? `<th scope="col">${e(parts[1])}<span class="scientific-column-unit">${e(parts[2])}</span></th>`:
     `<th scope="col">${e(c)}</th>`;
 }).join('')+'</tr>';
 resultTable.tBodies[0].innerHTML=results.map(r=>`<tr data-row-key="${e(r[cfg.key])}">`+
   cells[mode](r,extended).map(c=>`<td>${c}</td>`).join('')+'</tr>').join('');
 const note=get('scientific-notes');
 note.textContent=notes(f);note.hidden=false;
 count.textContent=invalid?'Enter a valid range with minimum at or below maximum.':
   `${results.length} of ${rows.length} ${cfg.noun}`;
 get('scientific-empty').hidden=Boolean(results.length||invalid);
 exportButton.textContent=`Download filtered ${cfg.noun} CSV`;
 exportButton.disabled=invalid;
 if(mode==='systems'&&!invalid){
   plotTokens=new Set(results.map(r=>r.token));
   window.dispatchEvent(new Event('rawdog-system-filter'));
 }
}
async function show(next){
 if(form.elements.query)saveForm();
 mode=next;
 const current = ++loadId;
 get('explorer-title').textContent=views[mode].title;
 for(const tab of document.querySelectorAll('[data-explorer-mode]')){
   if(tab.dataset.explorerMode===navMode(mode))tab.setAttribute('aria-current','page');else tab.removeAttribute('aria-current');
 }
 get('scientific-notes').hidden=true;
 get('selection-qualifiers').hidden=true;
 get('scientific-empty').hidden=true;
 exportButton.disabled=true;
 count.textContent='Loading '+views[mode].noun+'…';
 form.hidden=true;
 resultTable.tHead.replaceChildren();resultTable.tBodies[0].replaceChildren();
 try{
   if(!index){
     index=await cache('index.json');
     index.systems.forEach(s=>{s.names=[s.source_name,s.gaia_dr3_id,s.source_id,...s.aliases];sources.set(s.source_id,s);});
     store.set('systems',index.systems);
   }
   if(!store.has(next))store.set(next,await cache(next+'.json'));
   if(current!==loadId)return;
   renderForm();form.hidden=false;
   render();
 }catch(error){
   if(current!==loadId)return;
   count.textContent='This view could not be loaded.';
   const retry=document.createElement('button');
   retry.textContent='Retry';
   retry.addEventListener('click',()=>show(next),{once:true});
   count.append(' ',retry);
 }
}
function hashMode(){
 if(location.hash===views.radio.hash)return 'radio';
 if(location.hash===views.xray.hash)return 'xray';
 if(location.hash==='#catalog'||!location.hash)return 'systems';
 return null;
}
function csvRows(text){
 const rows=[];let row=[],value='',quoted=false;
 for(let i=0;i<text.length;i++){
   const char=text[i];
   if(char==='"'){
     if(quoted&&text[i+1]==='"'){value+='"';i++;}
     else if(quoted||value==='')quoted=!quoted;
     else throw new Error('Unexpected quotation in CSV');
   }else if(!quoted&&(char===','||char==='\n'||char==='\r')){
     row.push(value);value='';
     if(char!==','){
       if(char==='\r'&&text[i+1]==='\n')i++;
       rows.push(row);row=[];
     }
   }else value+=char;
 }
 if(quoted)throw new Error('Unclosed CSV field');
 if(row.length||value!==''){row.push(value);rows.push(row);}
 return rows;
}
function selectedCSV(text, column, keys){
 const [header,...rows]=csvRows(text);
 const offset=header.indexOf(column);
 const byKey=new Map(rows.map(row=>[row[offset],row]));
 if(offset<0||byKey.size!==rows.length||!keys.every(key=>byKey.get(key)?.length===header.length))throw new Error('CSV key mismatch');
 const quote=value=>'"'+value.replaceAll('"','""')+'"';
 return [header,...keys.map(key=>byKey.get(key))].map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n';
}
const bPath='data/phase-b-v1/generated/', cPath='data/phase-c-v1/generated/', dPath='assets/phase-d-v1/';
async function downloadFiltered(){
 const selectedMode=mode, cfg=views[selectedMode], keys=results.map(r=>r[cfg.key]);
 const root=cfg.phase==='b'?bPath:cfg.phase==='d'?dPath:cPath;
 exportButton.disabled=true;
 try{
  const response=await fetch(root+cfg.file);
  if(!response.ok)throw new Error('Scientific CSV unavailable');
  const csv=selectedCSV(await response.text(),cfg.key,keys);
  const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'})), a=document.createElement('a');
  a.href=url;a.download='RAWDOG-v1.1.0-filtered-'+selectedMode+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
 }catch(error){
  if(mode===selectedMode)count.textContent='Export failed. Retry or use the complete versioned CSV in Downloads.';
 }finally{
  if(mode===selectedMode && !rangeError(Object.fromEntries(new FormData(form)))) exportButton.disabled=false;
 }
}

const reportedError = (minus,plus,units='') => {
 if(!present(minus)&&!present(plus))return 'Unknown';
 if(present(minus)&&present(plus)&&Number(minus)===Number(plus))return '± '+num(plus)+units;
 return join([present(minus)?'−'+num(minus)+units:'',present(plus)?'+'+num(plus)+units:'']);
};
function radioDetail(r,bundle){
 const rid=r.radio_record_id, original=bundle.radio_normalized[rid], image=bundle.image[rid];
 const alternatives=bundle.alternatives.filter(row=>row.radio_record_id===rid);
 const reported=original?.original_text || original?.legacy_reported_flux_text;
 const display={...original,...r,image};
 const normalizedFields=['record_origin','scope','unit','value','range_low','range_high','limit_value','availability','missing_reason','censoring',
   'publication_detection_status','publication_significance','publication_significance_definition','rawdog_evidence_class',
   'uncertainty_basis','uncertainty_convention','uncertainty_representation','publication_unit','publication_value','publication_error_minus','publication_error_plus',
   'original_unit','original_value','original_lower_bound','original_upper_bound','original_limit_type',
   'standardized_error_minus','standardized_error_plus','adopted_error_minus','adopted_error_plus','compilation_floor_fraction','compilation_numerical_inflation',
   'frequency_reference_ghz','frequency_reference_type','frequency_reference_source','frequency_evidence_location','frequency_nominal_center_ghz',
   'frequency_nominal_bandwidth_ghz','frequency_low_ghz','frequency_high_ghz','frequency_bounds_type','frequency_bounds_source','frequency_original_text',
   'frequency_compilation_low_ghz','frequency_compilation_high_ghz','frequency_compilation_reference_key','time_original_text',
   'time_mjd','time_mjd_precision_days','time_iso','time_scale','time_precision','qualification'];
 const timing=['epoch_text','time_iso','time_mjd','time_scale','time_qualification','integration_s','time_resolution_s','event_count','emission_state'];
 const quality=['input_measurement_ids','primary_measurement_id','parent_record_id','relationship_role','independence_status','observation_group_id',
   'equivalence_group_id','quality_flags','limit_sigma','flux_origin','frequency_scaled_status','eligibility_status','eligibility_reason','uncertainty_status',
   'flux_uncertainty_convention','distance_uncertainty_convention','distance_role'];
 const linked=(bundle.polarization_links[rid]||[]).map(mid=>`<a href="${sourceURL(r.source_id,recordSection('pol',mid))}">${e(mid)}</a>`).join(', ');
 let body=`<p><strong>${e(label(r.observable))}</strong> · ${e(label(r.statistic))} · ${e(label(r.scope))}</p>
 <p>Standardized input ${radioFlux(display)}<br>${frequency(r)}</p>
 ${original&&(present(original.original_error_minus)||present(original.original_error_plus))?`<p>Reported error · ${reportedError(original.original_error_minus,original.original_error_plus)} ${e(unit(original.original_unit))}</p>`:''}
 ${reported?`<p>Reported wording · ${e(reported)}</p>`:''}
 ${radioEvidence(r,original)}
 <p><strong>Radio measurement references</strong> · ${references([...new Set([primary(r),...referenceKeys(r)])].join('; '))} · ${e(r.evidence_location||'See original evidence')}</p>
 <p>${observationLink(r.observation_id)} ${evidence(r.input_measurement_ids)}</p>
 <p><strong>Preferred distance</strong> · ${present(r.distance_pc)?num(r.distance_pc,6)+' pc · '+distanceProvenance(bundle,r.distance_measurement_id):'Unavailable'}</p>
 <p><strong>Lν</strong> ${radioLum(r,'lnu')} erg s⁻¹ Hz⁻¹ · <strong>νLν</strong> ${radioLum(r,'nu_lnu')} erg s⁻¹</p>
 ${r.distance_role==='reference_normalization_only'?`<p><strong>Computational 1 kpc coefficient</strong> · Lν ${radioLum(r,'lnu',true)} erg s⁻¹ Hz⁻¹ · νLν ${radioLum(r,'nu_lnu',true)} erg s⁻¹. Physical distance unavailable.</p>`:''}
 ${r.eligibility_reason?`<p>Derivation status · ${e(label(r.eligibility_reason))}</p>`:''}
 ${alternatives.map(a=>`<p><strong>Alternative distance</strong> · ${num(a.distance_pc,6)} pc · ${distanceProvenance(bundle,a.distance_measurement_id)} · Lν ${radioLum(a,'lnu')} erg s⁻¹ Hz⁻¹ · νLν ${radioLum(a,'nu_lnu')} erg s⁻¹ · same radio evidence</p>`).join('')}
 ${namedFields(r,timing)}
 ${image?detail('Image, point-source eligibility and resolution',
     `<p>Original image unit · ${e(unit(image.original_image_unit||image.image_unit))}</p>
      <p>${e(image.assumption)} ${e(image.resolution_note)}</p><p>${references(image.reference_keys)} · ${e(image.evidence_location)}</p>`+
     namedFields(image,['conversion_status','conversion_method','withheld_reason','image_value_ujy_beam','image_range_low_ujy_beam',
       'image_range_high_ujy_beam','image_limit_ujy_beam','image_rms_ujy_beam','image_rms_origin','limit_sigma','reported_error_minus','reported_error_plus'])):''}
 ${detail('Original and standardized evidence', original?namedFields(original,normalizedFields):
   '<p>Phase C supplement from the original ledger and image assessment.</p>'+evidence(r.input_measurement_ids))}
 ${detail('Uncertainties, shared inputs and survey provenance',
  '<p>Distance-only endpoints show the response to distance at fixed measurement. Unknown errors remain unknown.</p>'+
  namedFields(r,[...quality,...keyFields(r,/(distance_only|flux_only|combined_statistical|flux_error|range_.*error)/)])+
  namedFields(bundle.survey[rid],['program_id','provenance_role','secondary_compilation_reference_keys','selection_qualification'])+
  (linked?`<p>Polarization via shared measurement IDs · ${linked}</p>`:''))}`;
 return detail(`${e(rid)} · ${e(label(r.emission_category))} · ${e(label(r.eligibility_status))}`,body,recordSection('radio',rid));
}
function polDetail(r){
 const shape=metric(r.value,r.range_low,r.range_high,r.limit_value,r.censoring);
 return detail(`${e(r.record_id)} · ${e(label(r.observable))}`,
   `<p><strong>${shape} ${printUnit(r.unit)}</strong> · ${e(label(r.censoring))} · ${e(label(r.availability))}</p>
   <p>Literature · ${references(r.reference_keys)} · ${e(r.evidence_location)}</p>
   <p>${evidence(r.measurement_id)}</p>`+namedFields(r,[
   'polarization_component','stokes_or_correlation','handedness','sign_representation','sign_convention','original_text','original_epoch_or_state',
   'original_value','original_unit','original_error_minus','original_error_plus','uncertainty_convention','limit_sigma','pulse_context']),
   recordSection('pol',r.record_id));
}
function xrayDetail(r,bundle){
 const direct=bundle.direct.filter(row=>row.related_luminosity_measurement_id===r.measurement_id);
 const original=originalX(r);
 const value=metric(r.value,r.range_low,r.range_high,r.limit_value,r.censoring,'Unavailable');
 return detail(`${e(r.measurement_id)} · ${e(label(r.record_kind))} · ${e(label(r.rescaling_status))}`,
  `<p><strong>Original representation</strong> · ${original}</p>
   <p><strong>Standardized luminosity</strong> · ${value} ${printUnit(r.unit)}</p>
   <p><strong>At adopted distance</strong> · ${xLum(r)} erg s⁻¹ · ${e(label(r.rescaling_status))}</p>
   ${r.withheld_reason?`<p>Evaluation · ${e(label(r.withheld_reason))}</p>`:''}
   <p>Model and band · ${xBand(r)} · ${e(join([label(r.absorption_convention),r.spectral_model,r.component]))}</p>
   <p>Literature · ${references(r.reference_keys)} · ${e(r.evidence_location)}</p>
   <p>${evidence(r.measurement_id)} ${evidence(r.related_flux_measurement_id)}</p>
   ${r.preferred_distance_measurement_id?`<p><strong>Preferred distance input</strong> · ${distanceProvenance(bundle,r.preferred_distance_measurement_id)}</p>`:''}
   ${direct.length?`<p>Shared exposure with direct flux routes ${direct.map(row=>sourceLink(row.source_id,row.flux_measurement_id,recordSection('direct',row.flux_measurement_id))).join(', ')}</p>`:''}
   ${namedFields(r,['derivation_route','rescaling_method','rescaling_factor','original_evaluation_distance_pc','normalization_distance_pc','normalization_exponent',
     'normalization_value','normalization_limit_low','normalization_limit_high','preferred_distance_pc','original_epoch_or_state','time_scale','emission_state',
     'confidence_percent','limit_sigma','uncertainty_convention','uncertainty_status','observation_group_id',
     'shared_input_parent_measurement_id','review_note'])}
   ${detail('Original values and distance-only sensitivity',
        '<p>Distance-only endpoints are conditional on the original model and reference luminosity.</p>'+
        namedFields(r,keyFields(r,/^(original_|error_|distance_|.*distance_only_)/)))}
   ${evidence(r.shared_input_parent_measurement_id!==r.measurement_id?r.shared_input_parent_measurement_id:'')}`,
  recordSection('xray',r.measurement_id));
}
function directDetail(r,bundle){
 const other=sourceLink(r.source_id,r.related_luminosity_measurement_id,recordSection('xray',r.related_luminosity_measurement_id));
 return detail(`${e(r.flux_measurement_id)} · Direct flux-based calculation`,
   `<p><strong>${metric(r.value_erg_s,null,null,r.limit_erg_s,r.censoring)} erg s⁻¹</strong> · ${xBand(r)} · ${e(label(r.absorption_convention))}</p>
    <p>${e(r.spectral_model)} · absorption evidence ${e(r.absorption_evidence||'unavailable')}</p>
    <p>Related luminosity ${other} shares observing context ${e(r.observation_group_id)}.</p>
    <p>Literature · ${references(r.reference_keys)} · ${e(r.evidence_location)}</p>
    <p>${evidence(r.flux_measurement_id)}</p>
    <p><strong>Distance input</strong> · ${distanceProvenance(bundle,r.distance_measurement_id)}</p>
    ${namedFields(r,['method','epoch_or_state','distance_pc','flux_value_erg_cm2_s','flux_limit_erg_cm2_s','censoring',
        'flux_uncertainty_convention','distance_uncertainty_convention','uncertainty_status','flux_only_error_minus_erg_s','flux_only_error_plus_erg_s',
        'distance_only_lower_erg_s','distance_only_upper_erg_s'])}`,recordSection('direct',r.flux_measurement_id));
}
function sourceDistances(s,b){
 const adopted=b.adopted_distance;
 const fields=s.preferred_distance_pc?distanceCell(s):'Preferred distance unavailable';
 const alternatives=b.distance_evidence.filter(r=>r.distance_status!=='preferred_input');
 const method=[adopted.distance_method,adopted.distance_uncertainty_convention,adopted.counterpart_qualification].filter(Boolean);
 return `<p><strong>${fields}</strong> ${evidence(adopted.distance_measurement_id)}</p>
  <p>${e(adopted.adoption_rationale||adopted.missing_distance_reason)} ${e(method.join(' · '))}</p>
  <p>${references(adopted.distance_reference_keys)} ${e(adopted.distance_evidence_location)}</p>
  ${adopted.cmd_distance_pc?`<p>Published CMD input · ${num(adopted.cmd_distance_pc,6)} pc ${evidence(adopted.cmd_distance_measurement_ids)}. See the frozen figure methodology.</p>`:''}
  ${alternatives.length?detail(`Alternative distance evidence (${alternatives.length})`, '<ul class="science-distances">'+
   alternatives.map(r=>`<li>${evidence(r.distance_measurement_id)} ${e(r.original_distance_text||
    [r.distance_pc,r.distance_lower_pc,r.distance_upper_pc].filter(present).join(' / ')+' pc')} · ${e(label(r.distance_kind))}
    ${sub(join([r.distance_method,r.distance_uncertainty_convention,r.distance_assumptions,r.distance_evidence_location]))}
    ${references(r.distance_reference_keys)}</li>`).join('')+'</ul>') : noEvidence('No alternative distance evidence in the catalog.')}`;
}
function issueList(bundle){
 const kinds=[...new Set(bundle.review.map(r=>r.issue_nature))];
 return '<p>The historical register tracks evidence questions, scientific limitations, access and corrections. The 315 historical open items represent multiple issue types.</p>'+
  kinds.map(kind=>detail(e(label(kind)),bundle.review.filter(r=>r.issue_nature===kind).map(r=>detail(
    `${e(r.issue_id)} · ${e(r.parameter)} · ${e(r.issue_state)}`,
    namedFields(r,['severity','public_status','why_it_matters','competing_evidence','needed_action','classification_basis','research_date'])+
    '<p>'+references(r.references)+'</p>')).join(''))).join('')+
  (bundle.corrections.length?detail('Implemented development corrections',bundle.corrections.map(r=>detail(e(r.record_id),
   namedFields(r,['before','after','rationale','evidence_location','regression'])+'<p>'+references(r.reference_keys)+'</p>')).join('')):'')+
  '<p><a href="docs/USER_GUIDE.md#known-limitations">Known limitations and review-register guidance</a></p>';
}
function sourceFacts(s){
 return namedFields(s,['preferred_orbital_period_h','preferred_wd_spin_period_s','preferred_ip_beat_period_s',
   'preferred_radio_recurrence_period_s','preferred_wd_mean_photospheric_field_mg','preferred_wd_polar_field_mg',
   'preferred_wd_local_emission_region_field_mg','preferred_radio_emission_region_field_gauss'])+
   '<p>Original timing, field and counterpart measurements are in the source evidence.</p>';
}
async function sourceHTML(sid){
 if(legacy)return '';
 try{
  const data=index||await cache('index.json');
  const s=data.systems.find(r=>r.source_id===sid);
  if(!s)return '';
  const b=await cache('sources/'+s.token+'.json');
  const astrometry=b.coordinates.map(r=>detail(e(label(r.coordinate_product)),
    namedFields(r,['ra_deg','dec_deg','frame','equinox','reference_epoch','procedure','proper_motion_application','qualification',
      'input_ra_deg','input_dec_deg','input_coordinate_frame','input_equinox','input_reference_epoch','pm_ra_cosdec_mas_yr','pm_dec_mas_yr',
      'historical_covariance_status'])+'<p>'+references(r.coordinate_reference_keys)+' '+evidence(r.coordinate_measurement_ids)+'</p>')).join('');
  return `<div class="science-source">
  <h2 id="scientific-source" tabindex="-1">${e(s.source_name)}</h2>
  <p>${e(join([list(s.classification_labels).map(label).join(', '),label(s.white_dwarf_host_confidence)+' WD-host confidence']))}</p>
  ${s.magnetic_subclass_or_status?`<p>${e(s.magnetic_subclass_or_status)}</p>`:''}
  <p class="science-break">Source ID · ${e(s.source_id)}</p>
  ${detail('Aliases, counterpart and astrometry',
     `<p>${e(s.aliases.join(' · '))}</p><p>Gaia DR3 · ${e(s.gaia_dr3_id||'Unavailable')}</p>${b.search_alias_provenance.map(a=>`<p>${e(a.alias)} · ${reference(a.reference_key)} · ${e(a.evidence_location)}</p>`).join('')}${astrometry}`)}
  ${section('scientific-distances','Adopted and alternative distances',sourceDistances(s,b))}
  ${detail('Timing and magnetic fields · system properties',sourceFacts(s))}
  ${section('scientific-radio','Radio measurements',b.radio.length?b.radio.map(r=>radioDetail(r,b)).join(''):noEvidence('No evaluated radio rows.'))}
  ${detail(`Polarization evidence (${b.polarization.length})`,b.polarization.length?b.polarization.map(polDetail).join(''):'<p>No normalized polarization records.</p>','scientific-polarization')}
  ${section('scientific-xray','X-ray luminosity and evidence',b.xray.length?b.xray.map(r=>xrayDetail(r,b)).join('')+b.direct.map(r=>directDetail(r,b)).join(''):noEvidence('No standardized X-ray luminosity records.'))}
  ${detail('Corrections and review issues',issueList(b),'scientific-review')}
  <p><a download href="assets/phase-d-v1/sources/${e(s.token)}.json">Download this source’s website data (JSON)</a></p></div>`;
 }catch(error){
   return '<div class="science-source"><p id="scientific-source" role="alert">Candidate details unavailable. Original source evidence and versioned downloads are available below.</p></div>';
 }
}
const downloadGroups=[
 ['Systems', [
  [cPath+'rawdog_systems_core.csv','Core catalog'],[cPath+'source_aliases.csv','System aliases'],
  [cPath+'adopted_distances.csv','Preferred distances'],[cPath+'distance_evidence.csv','Distance evidence'],
  ['data/v1.0.4/rawdog_gaia_counterparts.csv','Gaia / CDS counterparts · see source credits'],
 ]],
 ['Radio', [
  [bPath+'radio_measurements.csv','Normalized measurements'],[cPath+'radio_luminosities.csv','Luminosity evaluation'],
  [cPath+'radio_analysis_sample.csv','Conservative selection'],[cPath+'radio_alternative_distances.csv','Alternative distances'],
  [bPath+'polarization_measurements.csv','Polarization'],[cPath+'radio_image_brightness.csv','Image-brightness assessments'],
  [cPath+'radio_measurement_relationships.csv','Measurement relationships'],
 ]],
 ['X-ray', [
  [cPath+'xray_measurements.csv','Standardized evidence'],[cPath+'xray_luminosities.csv','Distance-evaluated luminosities'],
  [dPath+'xray_direct_flux_view.csv','Direct flux routes with absorption field'],
  [cPath+'xray_direct_flux_routes.csv','Phase C direct flux inputs'],
 ]],
 ['Evidence and methods', [
  ['data/v1.0.4/rawdog_measurements.csv','Original evidence ledger'],['data/v1.0.4/rawdog_references.csv','Reference manifest'],
  [cPath+'observing_programs.csv','Observing programmes'],[cPath+'radio_survey_provenance.csv','Radio survey links'],
  [cPath+'eligibility_report.csv','Eligibility report'],[bPath+'coordinates.csv','Coordinate provenance'],
  [bPath+'review_register.csv','Review register'],[bPath+'correction_register.csv','Correction register'],
  ['data/phase-b-v1/schema.json','Phase B schema (JSON)'],['data/phase-c-v1/schema.json','Phase C schema (JSON)'],[cPath+'SHA256SUMS.txt','Phase C checksums'],
  [dPath+'SHA256SUMS.txt','Phase D website data checksums'],
 ]],
];
function renderDownloads(){
 const groups=downloadGroups.map(([heading,files])=>`<div><h4>${heading}</h4><ul>${files.map(([path,title])=>
   `<li><a download href="${path}">${title}</a></li>`).join('')}</ul></div>`).join('');
 get('scientific-downloads').innerHTML=`<h3>v1.1.0 scientific products</h3>
 <p><a id="release-archive" href="https://github.com/PSR-Jake/RAWDOG/releases/download/v1.1.0/RAWDOG-v1.1.0.zip">Download v1.1.0 archive (ZIP)</a> · <a href="https://github.com/PSR-Jake/RAWDOG/releases/tag/v1.1.0">Release assets and checksums</a></p>
 <p><a href="docs/USER_GUIDE.md">User guide and download guide</a> · <a href="docs/PHASE_C_DATA_DICTIONARY.md">Data dictionary and methods</a> ·
 <a href="docs/RELEASE_1.1.0.md">Build and archive validation</a> · <a href="docs/MIGRATION_1.1.0.md">Migration guide</a></p>
 <div class="download-grid scientific-download-grid">${groups}</div><h3>Historical v1.0.4 downloads</h3>`;
}

window.phaseD={
 sourceHTML, viewHash:()=>legacy?'#catalog':views[mode].hash,
 systemTokens:()=>legacy||legacyFilters?null:plotTokens,
 useHistoricalFilters:()=>{legacyFilters=true;},
 evidenceCorrection:mid=>index?.dr2_corrections?.[mid],
 updateSourceNav:show=>{document.querySelector('[data-jump="scientific-source"]').hidden=!show;},
};
const historical=get('historical-table');
if(legacy){
 historical.open=true;
 get('catalog').hidden=true;
 get('historical-catalog').id='catalog';
 document.querySelectorAll('[data-explorer-nav]').forEach(a=>a.hidden=true);
 const citation=get('scientific-downloads');
 citation.hidden=true;
 const phaseB=new URLSearchParams(location.search).get('phase-b')==='1';
 const description=phaseB?'Phase B preview · evidence v1.0.4':'Historical v1.0.4 · web r26';
 document.querySelector('.eyebrow').textContent=description;
 document.querySelector('.detail-version').textContent=description;
 get('footer-version').textContent='RAWDOG · '+description;
 get('version-provenance').hidden=true;
 document.title='RAWDOG · '+description;
 return;
}
renderDownloads();
form.addEventListener('submit',event=>event.preventDefault());
form.addEventListener('input',event=>{
 if(event.target.name==='view'){
   const next=event.target.value;show(next);return;
 }
 if(mode==='systems')legacyFilters=false;
 render();
});
form.addEventListener('reset',()=>setTimeout(()=>{
 if(form.elements.view)form.elements.view.value=mode;
 if(mode==='systems')legacyFilters=false;
 render();
},0));
exportButton.addEventListener('click',downloadFiltered);
window.addEventListener('hashchange',()=>{
 const next=hashMode();
 if(next&&navMode(mode)!==next)show(next);
});
for(const nav of document.querySelectorAll('[data-explorer-mode], [data-explorer-nav]'))nav.addEventListener('click',()=>{
 const next=nav.dataset.explorerMode||(nav.hash===views.radio.hash?'radio':'xray');
 if(location.hash===nav.hash&&navMode(mode)!==next)show(next);
});
show(hashMode()||'systems');
})();

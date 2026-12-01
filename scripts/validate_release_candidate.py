#!/usr/bin/env python3
"""Check RAWDOG scientific products in a checkout or extracted release archive."""
import argparse
import csv
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from math import pi
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT / 'data/v1.0.4'
B = ROOT / 'data/phase-b-v1/generated'
C = ROOT / 'data/phase-c-v1/generated'
D = ROOT / 'assets/phase-d-v1'
RELEASE = ROOT / 'release/1.1.0'
FROZEN_ZIP_SHA = '2ac295fa97d8efc249e9c63cb47c367986d747eb120a10215d29c7325d9053fb'
PC_CM = Decimal('3.08567758149e18')
SPHERE = 4 * Decimal(str(pi))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    with path.open(encoding='utf-8', newline='') as file:
        reader = csv.DictReader(file)
        return reader.fieldnames, list(reader)


def records(directory, basename):
    return load(directory / (basename + '.csv'))[1]


def index(rows, field):
    indexed = {row[field]: row for row in rows}
    require(len(indexed) == len(rows) and '' not in indexed, f'Duplicate or missing {field}')
    return indexed


def tokens(text):
    return {value.strip() for value in text.split(';') if value.strip()}


def close(found, expected, key, tolerance=Decimal('2e-9')):
    require(bool(found), f'{key}: expected {expected} but found empty')
    delta = abs(Decimal(found) - expected)
    require(delta <= abs(expected) * tolerance, f'{key}: expected {expected}, got {found}')


def scientific_inventory():
    members = index(records(FROZEN, 'rawdog_source_summary'), 'source_id')
    ledger = index(records(FROZEN, 'rawdog_measurements'), 'measurement_id')
    excluded = records(FROZEN, 'rawdog_excluded_counterparts')
    excluded_ids = {mid for row in excluded for mid in tokens(row['measurement_ids'])}
    require(excluded_ids == {key for key, row in ledger.items() if row['source_id'] not in members},
            'Excluded evidence membership differs from recorded counterpart IDs')
    refs = records(FROZEN, 'rawdog_references')
    index(refs, 'key')
    index(refs, 'id')
    core_header, core = load(C / 'rawdog_systems_core.csv')
    require(index(core, 'source_id').keys() == members.keys(), 'Core membership differs from frozen catalog')
    distances = index(records(C, 'adopted_distances'), 'source_id')
    require(distances.keys() == members.keys(), 'Distance membership differs from frozen catalog')
    radio = index(records(C, 'radio_luminosities'), 'product_id')
    sample = index(records(C, 'radio_analysis_sample'), 'product_id')
    alt = index(records(C, 'radio_alternative_distances'), 'product_id')
    normalized_radio = index(records(B, 'radio_measurements'), 'record_id')
    xray_b = index(records(B, 'xray_measurements'), 'measurement_id')
    xray = index(records(C, 'xray_luminosities'), 'measurement_id')
    direct = index(records(D, 'xray_direct_flux_view'), 'flux_measurement_id')
    historical_review = index(records(FROZEN, 'rawdog_review_issues'), 'issue_id')
    review = index(records(B, 'review_register'), 'issue_id')
    corrections = records(B, 'correction_register')
    for key, row in historical_review.items():
        require(all(review[key][column] == value for column, value in row.items()), f'Historical review changed: {key}')
    require(set(normalized_radio) | {'M04481'} == {row['radio_record_id'] for row in radio.values()}, 'Radio normalization coverage')
    require(set(xray_b) == set(xray) and
            all(all(xray[mid][k] == v for k, v in b.items()) for mid, b in xray_b.items()),
            'X-ray evaluation did not preserve standardized evidence')
    require(set(sample) <= set(radio) and set(sample).isdisjoint(alt), 'Alternative distances entered default selection')
    require(set(sample) == {k for k, row in radio.items() if row['recommended_group_representative'] == 'True'} and
            len({row['observation_group_id'] for row in sample.values()}) == len(sample), 'Conservative selection group mismatch')
    for row in [*radio.values(), *alt.values()]:
        mids = tokens(row['input_measurement_ids'])
        require(row['source_id'] in members and not mids.intersection(excluded_ids) and
                all(ledger[mid]['source_id'] == row['source_id'] for mid in mids), f'Radio evidence join {row["product_id"]}')
    coordinates = records(B, 'coordinates')
    inventory = {
        'systems': len(members),
        'preferred_distances': sum(bool(r['distance_pc']) for r in distances.values()),
        'historical_observation_ids': len(index(records(FROZEN, 'rawdog_radio_observations'), 'observation_id')),
        'original_evidence_ids': len(ledger), 'excluded_counterpart_evidence': len(excluded_ids), 'bibliographic_ids': len(refs),
        'phase_b_radio': len(normalized_radio), 'radio_evaluation': len(radio),
        'eligible_spectral': sum(r['eligibility_status'] == 'eligible' for r in radio.values()),
        'absolute_radio': sum(r['distance_role'] == 'preferred' for r in radio.values()),
        'normalized_only_radio': sum(r['distance_role'] == 'reference_normalization_only' for r in radio.values()),
        'frequency_scaled': sum(r['frequency_scaled_status'] == 'available' for r in radio.values()),
        'conservative_radio': len(sample), 'polarization': len(index(records(B, 'polarization_measurements'), 'record_id')),
        'coordinates': len(coordinates), 'xray_standardized': len(xray_b),
        'xray_rescaled': sum(r['rescaling_status'] == 'rescaled' for r in xray.values()),
        'xray_retained': sum(r['rescaling_status'] == 'existing_retained' for r in xray.values()),
        'xray_direct_flux': len(direct), 'core_columns': len(core_header), 'historical_review': len(historical_review),
        'historical_review_open': sum(r['issue_state'].lower() == 'open' for r in historical_review.values()),
        'correction_entries': len(corrections),
    }
    expected = dict(zip(inventory.keys(), (59, 51, 100, 7219, 74, 672, 353, 354, 305, 274, 31, 163, 141,
                                            628, 175, 58, 33, 3, 3, 43, 323, 315, 49), strict=True))
    require(inventory == expected, f'Inventory mismatch: {[(k, expected[k], n) for k,n in inventory.items() if expected[k]!=n]}')
    return inventory, distances, radio, alt, xray, direct, coordinates


def radio_validation(distances, radio, alternatives):
    by_name = index(list(distances.values()), 'source_name')
    for name, distance, mid in (
        ('GLEAM-X J0704-37', '380.0', 'M04418'),
        ('ILT J1101+5521', '503.860168', 'M04294'),
        ('ASKAP J174508.9-505149', '322.0', 'M04669'),
        ('ASKAP J144834-685644', '', ''),
        ('GPM J071507-114153', '', ''),
    ):
        require((by_name[name]['distance_pc'], by_name[name]['distance_measurement_id']) == (distance, mid),
                f'Adoption changed for {name}')
    require(Counter(r['distance_measurement_id'] for r in alternatives.values()) == {'M04296':8, 'M04422':1},
            'Alternative distance calculation mismatch')
    for row in alternatives.values():
        default = radio[row['default_product_id']]
        require(row['source_id'] == default['source_id'] and row['input_measurement_ids'] == default['input_measurement_ids']
                and row['distance_role'] == 'alternative', f'Alternative evidence changed for {row["product_id"]}')
    images = index(records(C, 'radio_image_brightness'), 'radio_record_id')
    require(Counter(r['conversion_status'] for r in images.values()) == {'eligible':33,'withheld':11,'ineligible':5}, 'Image eligibility count')
    require(images['R0081']['image_unit'] == 'uJy beam-1' and images['R0081']['conversion_status'] == 'eligible'
            and Decimal(images['R0081']['image_value_ujy_beam']) == Decimal(22900), 'ASKAP image units or point-source policy')
    require(all(radio['RAD:'+rid]['eligibility_status'] == 'withheld' and images[rid]['conversion_status'] == 'withheld'
                for rid in ('R0077','R0078:pulse7')), 'Disputed quantity or ineligible brightness was adopted')
    checks = Counter()
    for key, r in {**radio, **alternatives}.items():
        prefix = 'lnu_'
        if r['eligibility_status'] != 'eligible':
            require(not any(value for field, value in r.items() if field.startswith(('lnu_', 'nu_lnu_'))), f'Withheld value {key}')
            continue
        relative = r['distance_role'] == 'reference_normalization_only'
        if relative:
            require(not r['distance_pc'] and r['normalization_distance_pc']=='1000'
                    and not any(v for k,v in r.items() if k.startswith(('lnu_', 'nu_lnu_')) and '_at_1kpc_' not in k), f'Coefficient leak {key}')
        elif key in radio:
            require(r['distance_pc']==distances[r['source_id']]['distance_pc'], f'Distance link {key}')
        if r['censoring'] != 'none':
            require(not r['flux_value_ujy'] and not r['lnu_value_erg_s_hz'], f'Censoring lost {key}')
        distance = Decimal(r['distance_pc'] or '1000')
        factor = SPHERE * (distance * PC_CM)**2 * Decimal('1e-29')
        role = '_at_1kpc' if relative else ''
        fields = 0
        for shape in ('value','limit','range_low','range_high'):
            flux = r['flux_'+shape+'_ujy']
            if not flux or prefix+shape+role+'_erg_s_hz' not in r:
                continue
            expected = Decimal(flux) * factor
            close(r[prefix+shape+role+'_erg_s_hz'], expected, key)
            fields += 1
            checks['spectral_fields'] += 1
            freq_field = r.get('nu_lnu_'+shape+role+'_erg_s','')
            if r['frequency_scaled_status'] == 'available':
                close(freq_field, expected * Decimal(r['frequency_ghz']) * Decimal('1e9'), key)
                checks['frequency_scaled_fields'] += 1
            else:
                require(not freq_field, f'Unqualified reference frequency {key}')
            for side in ('lower','upper'):
                endpoint = r.get(prefix+shape+'_distance_only_'+side+'_erg_s_hz','')
                if endpoint:
                    close(endpoint, expected * (Decimal(r['distance_'+side+'_pc'])/distance)**2, key)
                    checks['distance_only_endpoints'] += 1
        for side in ('minus','plus'):
            propagated=r.get('lnu_flux_only_error_'+side+role+'_erg_s_hz')
            if propagated:
                close(propagated, Decimal(r['flux_error_'+side+'_ujy'])*factor, key)
                checks['flux_only_uncertainties']+=1
        require(fields > 0, f'Eligible row with no validated values {key}')
    return dict(checks)


def xray_validation(xray, direct):
    mapping = {
        'value': ('normalization_value','value'), 'range_low': ('range_low',), 'range_high': ('range_high',),
        'limit': ('normalization_limit_value','limit_value'),
        'model_limit_low': ('normalization_limit_low',), 'model_limit_high': ('normalization_limit_high',),
    }
    checks=Counter()
    for mid, r in xray.items():
        if r['censoring'] != 'none':
            require(not r['at_adopted_value_erg_s'], f'X-ray limit became a detection: {mid}')
        if r['rescaling_status'] not in ('rescaled','existing_retained'):
            require(not any(v for k,v in r.items() if k.startswith('at_adopted_')), f'Withheld X-ray value {mid}')
            continue
        factor = (Decimal(r['preferred_distance_pc']) / Decimal(r['original_evaluation_distance_pc'])) ** 2
        if r['rescaling_status']=='existing_retained':
            require(factor==1, f'Existing X-ray quantity was rescaled {mid}')
        close(r['rescaling_factor'],factor,mid)
        for field, origins in mapping.items():
            found=r['at_adopted_'+field+'_erg_s']
            if found:
                source=next(r[key] for key in origins if r[key])
                close(found,Decimal(source)*factor,mid)
                checks['distance_evaluated_fields']+=1
    require(xray['M06052']['observation_group_id']==xray['M06053']['observation_group_id'] and
            xray['M06053']['rescaling_status']=='existing_retained', 'YZ Cnc shared-input qualification')
    require(all(xray[mid]['rescaling_status']=='existing_retained' for mid in ('M04492','M04493')), 'GLEAM-X double rescaling')
    require(xray['M06580']['energy_low_kev']=='0.3' and xray['M06580']['energy_high_kev']=='10', 'V341 Ara energy band')
    close(xray['M07159']['value'],Decimal('1.4e30'),'J1912 luminosity scale')
    close(xray['M06586']['value'],Decimal(10)**Decimal('32.9'),'V341 Ara normalization',Decimal('2e-9'))
    for flux_id,r in direct.items():
        limit=r['censoring']=='upper_limit'
        flux=r['flux_limit_erg_cm2_s'] if limit else r['flux_value_erg_cm2_s']
        expected=SPHERE*(Decimal(r['distance_pc'])*PC_CM)**2*Decimal(flux)
        close(r['limit_erg_s'] if limit else r['value_erg_s'],expected,flux_id)
        parent=xray[r['related_luminosity_measurement_id']]
        require(r['observation_group_id']==parent['observation_group_id'] and r['absorption_convention']=='unabsorbed'
                and bool(r['absorption_evidence']) and Decimal(r['energy_high_kev']) > Decimal(r['energy_low_kev']),
                f'Flux-specific provenance {flux_id}')
        checks['direct_flux_fields']+=1
    return dict(checks)


def coordinate_validation(rows):
    products=Counter(r['coordinate_product'] for r in rows)
    require(products=={'sky_map':59, 'website_table':59,'released_epoch_2000':57},'Astrometry product counts')
    table=index([r for r in rows if r['coordinate_product']=='website_table'],'source_name')
    require(table['U Gem']['reference_epoch']=='J2000.0'
            and table['GPM J071507-114153']['reference_epoch']=='J2016.0'
            and not table['ASKAP J144834-685644']['reference_epoch']
            and table['ASKAP J144834-685644']['frame']=='FK5_assumed', 'Astrometry frame/epoch qualifiers')
    historical=json.loads((ROOT/'assets/table_coordinates_fk5_j2000.json').read_text())
    for row in historical['systems']:
        saved=table[row['source_name']]
        for column in ('ra_deg','dec_deg','galactic_l_deg','galactic_b_deg'):
            require(abs(Decimal(str(row[column]))-Decimal(saved[column]))<Decimal('3e-9'),
                    f'Coordinate reproduction {row["source_name"]} {column}')
    return dict(products)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def archive_checksums():
    manifest = RELEASE / 'release-manifest.json'
    report = json.loads(manifest.read_text(encoding='utf-8'))
    require(report['catalog_version'] == '1.1.0' and report['website_revision'] == 'web r27'
            and report['evidence_snapshot'] == 'v1.0.4', 'Archive version metadata mismatch')
    expected = report['output_sha256']
    manifest_name = manifest.relative_to(ROOT).as_posix()
    checksums = {}
    for line in (RELEASE / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        checksum, name = line.split('  ', 1)
        path = PurePosixPath(name)
        require(re.fullmatch(r'[0-9a-f]{64}', checksum) is not None and bool(path.parts)
                and not path.is_absolute() and '..' not in path.parts and name == path.as_posix()
                and name not in checksums and (ROOT / name).resolve().is_relative_to(ROOT),
                f'Invalid archive checksum entry: {name}')
        require(digest(ROOT / name) == checksum, f'Archive checksum mismatch: {name}')
        checksums[name] = checksum
    require(manifest_name in checksums
            and {key: value for key, value in checksums.items() if key != manifest_name} == expected
            and len(checksums) + 1 == report['archive_member_count'], 'Archive manifest inventory mismatch')
    return {'release_manifest_version': report['schemas']['release_manifest'],
            'source_commit': report['source_commit'], 'verified_files': len(checksums)}


def archive_regressions(gpm_ecsv, barrett_input):
    phase_b_options = ['--archive-only']
    if gpm_ecsv:
        phase_b_options.extend(('--gpm-ecsv', str(gpm_ecsv.resolve())))
    if barrett_input:
        phase_b_options.extend(('--barrett-table1', str(barrett_input.resolve())))
    for script, options in (('test_phase_b.py', phase_b_options), ('test_phase_c.py', []),
                            ('test_phase_d.py', []), ('test_scoped_release.py', [])):
        subprocess.run([sys.executable, f'scripts/{script}', *options],
                       cwd=ROOT, stdout=sys.stderr, check=True)
    outside = {
        'frozen_v1.0.4_zip_bytes_and_crc': 'Historical ZIP is a separate release asset.',
        'v1.0.1_and_v1.0.2_retired_id_history': 'Earlier snapshots are outside this archive. The current retired-ID registry and absence are checked.',
        'git_checkout_reproduction_and_comparison': 'Requires the Git checkout. The archive compares the protected products to the reviewed checksums.',
        'live_browser_and_historical_download_checks': 'Requires the website checkout or deployed site.',
        'zip_container_sha256': 'Check the original ZIP separately against ARCHIVE_SHA256.txt before extraction.',
    }
    if not gpm_ecsv:
        outside['gpm_original_ecsv_comparison'] = 'The upstream file is separate. The packaged maxima and IDs are checked.'
    if not barrett_input:
        outside['barrett_table1_and_full_phase_b_regeneration'] = (
            'External input not supplied. Published statistics and packaged Phase B checksums are verified; '
            'the comparison with the original Table 1 input and full Phase B regeneration are skipped.')
    return {'regressions': 'passed within reported scope', 'not_checked': outside}


def browser_exports(directory):
    report=json.loads((directory/'browser-results.json').read_text())
    core=records(C,'rawdog_systems_core')
    yz=next(row['source_id'] for row in core if row['source_name']=='YZ Cnc')
    j1448=next(row['source_id'] for row in core if row['source_name']=='ASKAP J144834-685644')
    table=(
        ('systems',C/'rawdog_systems_core.csv','source_id',lambda r:r['source_id']=='gaia-dr3:5946454415417964032'),
        ('empty',C/'rawdog_systems_core.csv','source_id',lambda r:False),
        ('radio',C/'radio_luminosities.csv','product_id',lambda r:r['recommended_group_representative']=='True'
         and r['emission_category']=='continuum' and r['observable']=='flux_density' and bool(r['frequency_ghz'])
         and 1<=Decimal(r['frequency_ghz'])<=10),
        ('polarization',B/'polarization_measurements.csv','record_id',lambda r:r['source_id']==j1448),
        ('xray',C/'xray_luminosities.csv','measurement_id',lambda r:r['source_id']==yz),
        ('direct',D/'xray_direct_flux_view.csv','product_id',lambda r:r['flux_measurement_id']=='M04778' and r['absorption_convention']=='unabsorbed'),
        ('narrow',C/'radio_luminosities.csv','product_id',lambda r:r['radio_record_id']=='R0088'),
    )
    verified={}
    for engine,outcome in report['engines'].items():
        if outcome['status']!='passed':
            continue
        desktop={**outcome['desktop']['exports'],**outcome['narrow']['exports']}
        verified[engine] = {}
        for file,path,key,predicate in table:
            headers,all_rows=load(path)
            got,downloaded=load(directory/engine/(file+'.csv'))
            expected=index([row for row in all_rows if predicate(row)],key)
            require(headers==got and expected==index(downloaded,key) and desktop[file]==[row[key] for row in downloaded],
                    f'Browser export differs from selected authoritative rows: {engine}/{file}')
            verified[engine][file]={'rows':len(downloaded),'columns':len(headers)}
        require(digest(directory/engine/'historical.zip')==digest(ROOT/'data/RAWDOG-v1.0.4.zip'),
                f'Frozen browser archive differs: {engine}')
    require('chromium' in verified, 'Chromium full desktop and narrow browser exports required')
    return verified


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser-exports',type=Path)
    parser.add_argument('--archive-only', action='store_true', help='Validate an extracted v1.1.0 archive without Git or historical ZIPs')
    parser.add_argument('--gpm-ecsv', type=Path, help='Optional upstream pulse table for archive-mode Phase B regression')
    parser.add_argument('--barrett-table1', type=Path, help='External Table 1 CSV for full Phase B regeneration in archive mode')
    args=parser.parse_args()
    if (args.archive_only and args.browser_exports) or ((args.gpm_ecsv or args.barrett_table1) and not args.archive_only):
        parser.error('Use --browser-exports in checkout mode and external inputs in archive-only mode.')
    integrity = archive_checksums() if args.archive_only else {}
    inventory, distances, radio, alt, xray, direct, coords=scientific_inventory()
    result={
        'status':'passed', 'inventory':inventory, 'radio_checks':radio_validation(distances,radio,alt),
        'xray_checks':xray_validation(xray,direct), 'coordinate_products':coordinate_validation(coords),
    }
    if args.archive_only:
        result.update(mode='archive-with-barrett-source' if args.barrett_table1 else 'archive-only',
                      archive_integrity=integrity, **archive_regressions(args.gpm_ecsv, args.barrett_table1))
    else:
        frozen = digest(ROOT/'data/RAWDOG-v1.0.4.zip')
        require(frozen == FROZEN_ZIP_SHA, 'Frozen v1.0.4 ZIP checksum differs')
        result['frozen_release_sha256'] = frozen
    if args.browser_exports:
        result['browser_downloads']=browser_exports(args.browser_exports)
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__':
    main()

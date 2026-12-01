"""Astrometry, identifiers, and the historical scientific review register."""
from collections import defaultdict
from decimal import Decimal
import re

from .common import BASELINE, ROOT, ids, index, read_csv

UGEM = 'gaia-dr3:674214551557961984'
ISSUE_NATURE = {
    'Open evidence or interpretation question': 'evidence_or_interpretation',
    'Scientific judgment requested': 'scientific_judgment',
    'Awaiting access to the original source': 'original_source_access',
    'Awaiting additional data or reanalysis': 'additional_data_or_reanalysis',
    'Open qualification': 'known_scientific_limitation',
    'Resolved with evidence or reassigned outside the member sample': 'historical_resolution',
}


def epoch_2000_evidence(raw, measurements):
    fields = []
    for axis, raw_key, vizier_name in (
        ('ra', 'gaia_ra_j2000_deg', 'RAJ2000'),
        ('dec', 'gaia_dec_j2000_deg', 'DEJ2000'),
    ):
        target = Decimal(raw[raw_key])
        matching = [
            row for row in measurements
            if row['unit'] == 'deg'
            and row['value_numeric']
            and '2000' in row['parameter']
            and re.search(rf'(?:^|_){axis}(?:_|$)', row['parameter'].lower())
            and 'gaia' in row['reference_key'].lower()
            and abs(Decimal(row['value_numeric']) - target) < Decimal('5e-9')
        ]
        named = any(re.search(rf'\b_?{vizier_name}\b', row['location'], re.I) for row in matching)
        fields.append((vizier_name if named else '', matching))
    measurement_rows = fields[0][1] + fields[1][1]
    return fields[0][0], fields[1][0], measurement_rows


def coordinate_records(measurements):
    gaia = index(read_csv(BASELINE / 'rawdog_gaia_counterparts.csv'), 'source_id')
    properties = index(read_csv(BASELINE / 'rawdog_physical_properties.csv'), 'source_id')
    tables = index(read_csv(ROOT / 'assets/table_coordinates_fk5_j2000.csv'), 'source_id')
    local = defaultdict(list)
    for row in measurements:
        local[row['source_id']].append(row)

    for sky in read_csv(BASELINE / 'sky_plot_input.csv'):
        sid = sky['source_id']
        raw, physical, table = gaia[sid], properties[sid], tables[sid]
        gid = sky['gaia_dr3_id']
        pm_available = bool(physical['pmra_mas_yr'] and physical['pmdec_mas_yr'])
        source = {
            'source_id': sid, 'source_name': sky['source_name'], 'gaia_dr3_id': gid,
            'gaia_release': 'DR3' if gid else '',
            'original_catalog': 'VizieR I/355/gaiadr3' if gid else 'Anumarlapudi+25 Table 2',
            'pm_ra_cosdec_mas_yr': physical['pmra_mas_yr'],
            'pm_ra_error_mas_yr': physical['pmra_err_mas_yr'],
            'pm_dec_mas_yr': physical['pmdec_mas_yr'],
            'pm_dec_error_mas_yr': physical['pmdec_err_mas_yr'],
            'pm_origin': 'v1.0.4 physical properties, Gaia DR3 pmRA/pmDE' if pm_available else '',
            'historical_covariance_status': 'not_reconstructed' if gid else '',
        }
        ra, dec = sky['ra_deg'], sky['dec_deg']
        chronologic_epoch = 'J2016.0' if gid else ''
        sky_frame = 'ICRS' if gid else 'published_radio_frame_unspecified'
        sky_fields = {
            'input_ra_deg': ra, 'input_dec_deg': dec,
            'input_ra_column': 'RA_ICRS' if gid else 'RA (J2000)',
            'input_dec_column': 'DE_ICRS' if gid else 'Dec (J2000)',
            'input_coordinate_frame': sky_frame, 'input_reference_epoch': chronologic_epoch,
            'input_equinox': '',
            'coordinate_measurement_ids': sky['coordinate_measurement_ids'],
            'coordinate_reference_keys': sky['coordinate_reference_keys'],
            'input_product': 'sky_plot_input.csv',
        }
        yield {
            **source, **sky_fields, 'coordinate_product': 'sky_map',
            'ra_deg': ra, 'dec_deg': dec, 'galactic_l_deg': sky['galactic_l_deg'],
            'galactic_b_deg': sky['galactic_b_deg'], 'frame': sky_frame, 'equinox': '',
            'reference_epoch': chronologic_epoch,
            'procedure': 'native_position_galactic_transform' if gid else 'coarse_galactic_transform_assuming_icrs',
            'proper_motion_application': 'none',
            'qualification': sky['coordinate_qualification'],
        }

        table_fields = sky_fields
        table_epoch = chronologic_epoch
        procedure = 'native_icrs_to_fk5'
        inherited_motion = 'none'
        if gid and raw['gaia_ra_j2000_deg']:
            col_ra, col_dec, matched = epoch_2000_evidence(raw, local[sid])
            frame = 'FK5' if sid == UGEM else 'ICRS'
            equinox = 'J2000' if sid == UGEM else ''
            table_epoch = 'J2000.0'
            table_fields = {
                'input_ra_deg': raw['gaia_ra_j2000_deg'], 'input_dec_deg': raw['gaia_dec_j2000_deg'],
                'input_ra_column': col_ra, 'input_dec_column': col_dec,
                'input_coordinate_frame': frame, 'input_equinox': equinox,
                'input_reference_epoch': table_epoch,
                'coordinate_measurement_ids': '; '.join(row['measurement_id'] for row in matched),
                'coordinate_reference_keys': '; '.join(dict.fromkeys(
                    key for row in matched for key in ids(row['reference_key'])
                )),
                'input_product': 'rawdog_gaia_counterparts.csv:gaia_ra_j2000_deg/gaia_dec_j2000_deg',
            }
            inherited_motion = 'inherited_released_position'
            yield {
                **source, **table_fields, 'coordinate_product': 'released_epoch_2000',
                'ra_deg': raw['gaia_ra_j2000_deg'], 'dec_deg': raw['gaia_dec_j2000_deg'],
                'frame': frame, 'equinox': equinox, 'reference_epoch': table_epoch,
                'procedure': 'retain_released_epoch_2000_input',
                'proper_motion_application': inherited_motion,
                'qualification': raw['supplemental_note'] or 'Upstream propagation and covariance were not reconstructed.',
            }
            procedure = 'retain_qualified_fk5_input' if sid == UGEM else 'released_epoch_2000_icrs_to_fk5'
        elif not gid:
            procedure = 'retain_published_ra_dec_with_assumed_fk5_alignment'
        yield {
            **source, **table_fields, 'coordinate_product': 'website_table',
            'ra_deg': table['ra_deg'], 'dec_deg': table['dec_deg'],
            'galactic_l_deg': table['galactic_l_deg'], 'galactic_b_deg': table['galactic_b_deg'],
            'frame': 'FK5' if gid else 'FK5_assumed', 'equinox': 'J2000',
            'reference_epoch': table_epoch, 'procedure': procedure,
            'proper_motion_application': inherited_motion, 'qualification': table['qualification'],
        }


def review_register(rows):
    return [
        {**row, 'issue_nature': ISSUE_NATURE[row['public_status']],
         'classification_basis': 'Published review status retained as the starting classification'}
        for row in rows
    ]

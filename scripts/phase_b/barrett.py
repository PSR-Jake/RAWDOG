"""Validate the separately supplied Barrett et al. Table 1 transcription."""
import csv
from hashlib import sha256
from io import StringIO

from .common import index

COLUMNS = (
    'observation_id', 'published_name_or_catalog_alias', 'semester', 'band',
    'stokes_i_ujy', 'stokes_i_error_ujy', 'reported_composite_statistic',
)
CANONICAL_SHA256 = 'c85f022ade92084f060839729e032f3156b78fcfafdc5cd234830409fc62d107'


def load(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise ValueError('Barrett input has unexpected columns')
        rows = list(reader)
    if any(None in row or any(not value for value in row.values()) for row in rows):
        raise ValueError('Barrett input has missing or extra fields')
    indexed = index(rows, 'observation_id')
    out = StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=COLUMNS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(indexed[key] for key in sorted(indexed))
    if len(indexed) != 44 or sha256(out.getvalue().encode()).hexdigest() != CANONICAL_SHA256:
        raise ValueError('Barrett input does not match the reviewed canonical checksum')
    return indexed

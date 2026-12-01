#!/usr/bin/env python3
"""Generate or verify Phase C development tables without editing historical releases."""
import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile

from phase_c.build import PHASE_C as PHASE, products
from phase_b.common import ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=PHASE / 'generated')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(ROOT) and not output.is_relative_to(PHASE / 'generated'):
        parser.error('Repository writes are restricted to data/phase-c-v1/generated')
    files = products()
    if args.check:
        different = [name for name, content in files.items() if not (output / name).is_file()
                     or (output / name).read_bytes() != content]
        if different:
            parser.error('missing or stale products: ' + ', '.join(different))
    else:
        output.mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            with NamedTemporaryFile(dir=output, delete=False) as tmp:
                tmp.write(content)
                staged = Path(tmp.name)
            staged.chmod(0o644)
            staged.replace(output / name)
    print(f'{"Verified" if args.check else "Generated"} {len(files)} Phase C products at {output}')


if __name__ == '__main__':
    main()

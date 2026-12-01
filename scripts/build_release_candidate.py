#!/usr/bin/env python3
"""Build a versioned archive from a committed RAWDOG tree."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import importlib.metadata
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import zlib

ROOT = Path(__file__).resolve().parents[1]
RC = 'release/1.1.0-rc1'
FINAL = 'release/1.1.0'
GENERATED = (
    ('scripts/build_phase_b.py', 'data/phase-b-v1/generated'),
    ('scripts/build_phase_c.py', 'data/phase-c-v1/generated'),
    ('scripts/build_phase_d.py', 'assets/phase-d-v1'),
)
DATA_PREFIXES = ('data/v1.0.4/','data/phase-b-v1/', 'data/phase-c-v1/', 'data/phase-d-v1/')
PACKAGE_PREFIXES = (*DATA_PREFIXES,'assets/phase-d-v1/', 'docs/', 'examples/', 'scripts/',
                    'figures/v1.0.4/')
PACKAGE_FILES = {
    'README.md', 'PROJECT_GUIDE.md', 'requirements.txt', 'CITATION.cff', 'LICENSE', 'LICENSE-CC0', 'LICENSING.md',
    'RAWDOG_Phase_B_Report.md', 'RAWDOG_Phase_C_Report.md', 'RAWDOG_Phase_D_Report.md', 'RAWDOG_Phase_E_Report.md',
    'assets/logo.svg','assets/catalog.json','assets/reference_links.json',
    'assets/table_coordinates_fk5_j2000.csv','assets/table_coordinates_fk5_j2000.json',
}
BARRETT_PATH = 'data/phase-b-v1/barrett_table1.csv'
BARRETT_BLOB = '3f593e3160da8ecf27196db6f1c3c47b265122b9'


def verify_public_history(commit, base):
    subprocess.run(['git', '-C', str(ROOT), 'merge-base', '--is-ancestor', base, commit], check=True)
    for line in git('rev-list', '--objects', commit).splitlines():
        object_id, _, path = line.partition(' ')
        if object_id == BARRETT_BLOB or Path(path).name == Path(BARRETT_PATH).name:
            raise ValueError('The public release history contains the external Barrett transcription')


def sha(data):
    return sha256(data).hexdigest()


def hashes(directory):
    return {p.relative_to(directory).as_posix(): sha(p.read_bytes()) for p in sorted(directory.rglob('*')) if p.is_file()}


def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args], text=True).strip()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)+'\n', encoding='utf-8')


def unpack_commit(commit, temp, stage):
    snapshot = temp / 'source.tar'
    with snapshot.open('wb') as file:
        subprocess.run(['git','-C',str(ROOT),'archive','--format=tar',commit], stdout=file, check=True)
    with tarfile.open(snapshot) as archive:
        archive.extractall(stage,filter='data')


def regenerate(stage, barrett_input):
    commands = []
    for script, directory in GENERATED:
        original = hashes(stage / directory)
        command = [sys.executable, script, '--output', directory]
        manifest_command = ['python', *command[1:]]
        if script == 'scripts/build_phase_b.py' and barrett_input:
            command.extend(('--barrett-table1', str(barrett_input)))
            manifest_command.extend(('--barrett-table1', '<external-Barrett-Table1.csv>'))
        subprocess.run(command, cwd=stage, check=True)
        built = hashes(stage / directory)
        if original != built:
            changed = sorted(name for name in original.keys() | built.keys() if original.get(name)!=built.get(name))
            raise ValueError(f'{directory} diverges from tracked output: {changed}')
        commands.append(manifest_command)
    return commands


def environment():
    libraries = {}
    for name in ('astropy','matplotlib','numpy','pandas'):
        try:
            libraries[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            libraries[name]=None
    node = subprocess.check_output(['node','--version'],text=True).strip() if shutil.which('node') else None
    return {'python':sys.version.split()[0], 'dependencies':libraries, 'node':node, 'zlib':zlib.ZLIB_RUNTIME_VERSION}


def payload_files(stage, release_dir):
    prefixes = (*PACKAGE_PREFIXES, release_dir+'/')
    return sorted(p.relative_to(stage).as_posix() for p in stage.rglob('*')
                  if p.is_file() and '/__pycache__/' not in p.relative_to(stage).as_posix()
                  and (p.relative_to(stage).as_posix() in PACKAGE_FILES
                       or p.relative_to(stage).as_posix().startswith(prefixes)))


def make_archive(archive, stage, files, stamp, prefix):
    with ZipFile(archive,'w') as output:
        for name in sorted(files):
            info = ZipInfo(f'{prefix}/{name}', date_time=stamp)
            info.create_system=3
            info.external_attr=0o100644 << 16
            output.writestr(info, (stage/name).read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(archive) as output:
        if output.testzip() is not None or output.namelist()!=[f'{prefix}/{name}' for name in sorted(files)]:
            raise ValueError('Archive entry or CRC mismatch')
        for name in files:
            if sha(output.read(f'{prefix}/{name}')) != sha((stage/name).read_bytes()):
                raise ValueError(f'Archive byte mismatch: {name}')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--commit', default='HEAD', help='Commit containing the release source and review metadata')
    parser.add_argument('--output', required=True, type=Path, help='Empty output directory outside the repository')
    parser.add_argument('--barrett-table1', type=Path, help='External Barrett Table 1 input for release regeneration')
    args=parser.parse_args()
    output=args.output.resolve()
    if output.is_relative_to(ROOT) or output.exists() and (not output.is_dir() or any(output.iterdir())):
        parser.error('Use an empty output directory outside the repository.')
    commit=git('rev-parse','--verify',args.commit+'^{commit}')
    stamp=datetime.fromtimestamp(int(git('show','-s','--format=%ct',commit)),timezone.utc).timetuple()[:6]
    output.mkdir(parents=True,exist_ok=True)

    with TemporaryDirectory(prefix='rawdog-release-') as directory:
        temp=Path(directory)
        stage=temp/'source'
        unpack_commit(commit,temp,stage)
        release_dir = FINAL if (stage / FINAL).is_dir() else RC
        metadata_path = f'{release_dir}/metadata.json'
        metadata=json.loads((stage/metadata_path).read_text())
        barrett_input = args.barrett_table1.resolve() if args.barrett_table1 else None
        if release_dir == FINAL:
            if barrett_input is None or barrett_input.is_relative_to(ROOT):
                parser.error('The final build requires --barrett-table1 outside the repository.')
            verify_public_history(commit, metadata['public_base_commit'])
            if (stage / BARRETT_PATH).exists():
                raise ValueError('External Barrett transcription is present in the staged tree')
        browser_path=f'{release_dir}/browser-acceptance.json'
        browser_record=json.loads((stage/browser_path).read_text())
        required = ('chromium', 'firefox') if release_dir == FINAL else ('chromium',)
        if any(browser_record['engines'].get(name, {}).get('status') != 'passed' for name in required):
            raise ValueError(f'The archive requires desktop and narrow acceptance in {", ".join(required)}.')
        website_sources=('index.html','assets/app.js','assets/explorer.js','assets/style.css',
                         'assets/catalog.json','assets/reference_links.json','assets/phase-d-v1/SHA256SUMS.txt')
        website_sources_sha = {p:sha((stage/p).read_bytes()) for p in website_sources}
        commands=regenerate(stage, barrett_input if release_dir == FINAL else None)
        if release_dir == FINAL:
            subprocess.run([sys.executable, 'scripts/test_scoped_release.py'], cwd=stage, check=True)
            commands.append(['python', 'scripts/test_scoped_release.py'])
            if browser_record['website_source_sha256'] != website_sources_sha:
                raise ValueError('Website files differ from the accepted browser test inputs.')
        independent=subprocess.check_output([sys.executable, 'scripts/validate_release_candidate.py'],
                                            cwd=stage, text=True)
        validation=f'{release_dir}/scientific-validation.json'
        (stage/validation).write_text(independent, encoding='utf-8')
        commands.append(['python','scripts/validate_release_candidate.py'])
        manifest=f'{release_dir}/release-manifest.json'
        checksums=f'{release_dir}/SHA256SUMS.txt'
        paths=payload_files(stage, release_dir)
        entries={p:sha((stage/p).read_bytes()) for p in paths}
        inputs={p:d for p,d in entries.items() if p.startswith('data/v1.0.4/') or
                p.startswith(DATA_PREFIXES[1:]) and '/generated/' not in p or p in {
                    'assets/catalog.json','assets/reference_links.json','assets/table_coordinates_fk5_j2000.json',
                    'assets/table_coordinates_fk5_j2000.csv',metadata_path,'requirements.txt'}}
        release={**metadata, 'source_commit':commit, 'environment':environment(), 'commands':commands,
                 'input_sha256':inputs, 'output_sha256':entries, 'archive_member_count':len(paths)+2,
                 'browser_acceptance_record':browser_path,
                 'website_source_sha256':website_sources_sha,
                 'figure_policy':'Preserved original v1.0.4 plots; no figures generated in this build.',
                 'packaging':{'timestamp_utc':list(stamp), 'ordering':'lexicographic',
                              'compression':'deflate level 9', 'entry_permissions':'0644'}}
        if release_dir == FINAL:
            release['accepted_science_comparison'] = {
                'status': 'verified within the authorized DR2 metadata scope',
                'reviewed_hashes': f'{FINAL}/reviewed-scientific-sha256.json',
            }
            release['external_validation_input'] = {
                'source': 'Barrett et al. (2020), Table 1, arXiv:2004.11418v2',
                'instructions': 'docs/BARRETT_VALIDATION_INPUT.md',
                'included_in_archive': False,
                'full_phase_b_regeneration': 'verified with external input',
            }
        write_json(stage/manifest,release)
        with (stage/checksums).open('w',encoding='utf-8') as file:
            for name in sorted([*paths,manifest]):
                file.write(f'{sha((stage/name).read_bytes())}  {name}\n')
        prefix='RAWDOG-v'+(metadata['catalog_version'] if release_dir == FINAL else metadata['candidate_version'])
        archive=output/(prefix+'.zip')
        make_archive(archive,stage,[*paths,manifest,checksums],stamp,prefix)
        shutil.copyfile(stage/manifest,output/'release-manifest.json')
        shutil.copyfile(stage/checksums,output/'SHA256SUMS.txt')
        shutil.copyfile(stage/validation,output/'scientific-validation.json')
        (output/'ARCHIVE_SHA256.txt').write_text(f'{sha(archive.read_bytes())}  {archive.name}\n',encoding='utf-8')
    print(f'Built {archive.name} from {commit}, {release["archive_member_count"]} verified members')


if __name__=='__main__':
    main()

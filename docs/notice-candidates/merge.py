#!/usr/bin/env python3
# Review-only merge. Inputs are fixed historical candidates; no final license
# determination, runtime changes or automatic staging. Revisit pins on new builds.
# Validate file identities and preserve every original member without extraction.
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

INPUTS = {
    'qt-pdfium-notice-candidate-r15.zip': ('qt', 'e0e140f12faf343e02b35e593ada0fe240b8ca8a9d20a870e1b20efab4d3b146'),
    'pdfium-notice-increment-r16.zip': ('pdfium', 'd18c168844a35cd899d5fd7fdd3853d104788315e742ad3f95ecd7d18aa196fb'),
    'model-provenance-candidate-r16.zip': ('models', 'c8b5db048345884f66826bb1af819517a0e1feaadccf083f9362c197ff9c9a9d'),
}
AGPL_BLOB = 'dba13ed2ddf783ee8118c6a581dbf75305f816a3'


def main():
    parser = argparse.ArgumentParser(description=__doc__ or 'Merge notice review candidates only.')
    parser.add_argument('inputs', type=Path)
    parser.add_argument('agpl', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    files = {}
    for name, (prefix, expected) in INPUTS.items():
        path = args.inputs / name
        with path.open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != expected:
                raise ValueError(f'Unexpected input: {path}')
        with zipfile.ZipFile(path) as archive:
            for item in archive.infolist():
                if item.is_dir():
                    continue
                member = PurePosixPath(item.filename)
                if member.is_absolute() or '..' in member.parts or '\\' in item.filename:
                    raise ValueError(f'Unsafe member: {item.filename}')
                target = f'{prefix}/{member}'
                if target in files:
                    raise ValueError(f'Duplicate member: {target}')
                files[target] = archive.read(item)
    license_data = args.agpl.read_bytes()
    blob = b'blob ' + str(len(license_data)).encode() + b'\0' + license_data
    if hashlib.sha1(blob).hexdigest() != AGPL_BLOB:
        raise ValueError('AGPL text does not match both fixed upstream COPYING blobs')
    files['pymupdf-mupdf/AGPL-3.0.txt'] = license_data
    files['README.md'] = (
        '# Combined distribution notice review candidate\n\n'
        'Not a final compliance notice or release authorization. Original review '
        'materials are preserved in qt/, pdfium/ and models/. The full upstream '
        'PyMuPDF/MuPDF AGPL text is in pymupdf-mupdf/. See the repository '
        'docs/notice-candidates/README.md for sources, known gaps and staging instructions. '
        'No runtime ZIP or corresponding-source archive is modified.\n'
    ).encode()
    index = {'status': 'review candidate only', 'inputs': INPUTS, 'agpl_git_blob': AGPL_BLOB,
             'members': {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}}
    files['manifest.json'] = (json.dumps(index, indent=2) + '\n').encode()
    with zipfile.ZipFile(args.output, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            item = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            item.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(item, data)
    print(f'{args.output}: {len(files)} files')


if __name__ == '__main__':
    main()

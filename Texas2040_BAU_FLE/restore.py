"""Reassemble the original NPZ files from the GitHub download. No packages needed."""
from pathlib import Path
import hashlib
import tempfile

ROOT = Path(__file__).resolve().parent
EXPECTED = {
    'BAU_year.npz': '58348c5f3ba4d0c5de05c9365c7a8b08f995185386ff221511ee621bea5a648b',
    'FLEX_year.npz': '10bdb345ae0bc1e9cd1192e2f3846df27025eff03765f10511b797a9e555e913',
    'inputs_1h.npz': 'a4de256037234fb576926e07f974e59c9f00349565dc7bcafba865e6622a59ff',
}

def restore():
    for name, expected in EXPECTED.items():
        target = ROOT / name
        if target.exists():
            print('Keeping existing', name)
            continue
        digest = hashlib.sha256()
        with tempfile.NamedTemporaryFile(dir=ROOT, delete=False) as temp:
            tmp = Path(temp.name)
            for part in sorted(ROOT.glob(name + '.part[0-9][0-9][0-9]')):
                data = part.read_bytes()
                digest.update(data)
                temp.write(data)
        if digest.hexdigest() != expected:
            tmp.unlink()
            raise ValueError(f'Incomplete or corrupted download for {name}')
        tmp.replace(target)
        print('Restored and verified', name)

if __name__ == '__main__':
    restore()


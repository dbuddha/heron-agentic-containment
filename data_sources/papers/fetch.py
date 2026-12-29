"""Fetch missing papers and verify all files against the pinned checksums."""

import argparse
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen


HERE = Path(__file__).resolve().parent


def check_papers(offline):
    hashes = {}
    for line in (HERE / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        hashes[name] = digest
    sources = dict(line.split("\t") for line in (HERE / "sources.tsv").read_text().splitlines())
    if not sources or sources.keys() != hashes.keys():
        raise ValueError("The paper list and checksum list differ")
    for name, url in sources.items():
        path = HERE / name
        if path.name != name or not url.startswith("https://arxiv.org/pdf/"):
            raise ValueError(f"Unexpected paper source for {name}")
        exists = path.exists()
        if exists:
            data = path.read_bytes()
        elif offline:
            raise FileNotFoundError(f"{name} is missing. Run without --offline to fetch it.")
        else:
            print(f"Downloading {name} from {url}")
            with urlopen(url, timeout=60) as response:
                data = response.read()
        if sha256(data).hexdigest() != hashes[name]:
            raise ValueError(f"Checksum mismatch for {name}. No file was overwritten.")
        if not exists:
            with path.open("xb") as output:
                output.write(data)
        print(f"Verified {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="check existing files only")
    check_papers(parser.parse_args().offline)

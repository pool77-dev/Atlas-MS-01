from pathlib import Path
import hashlib
import json
import sys


METADATA_FILE = Path.home() / "atlas/context/storage/metadata/documents.jsonl"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()

    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)

    return h.hexdigest()


def main():
    if len(sys.argv) != 2:
        print("USO: python check_document.py <archivo>")
        sys.exit(1)

    source = Path(sys.argv[1]).expanduser().resolve()

    if not source.is_file():
        print("ERROR: archivo no encontrado")
        sys.exit(2)

    checksum = sha256_file(source)

    print("==============================================")
    print(" ATLAS — DOCUMENT CACHE CHECK")
    print("==============================================")
    print()
    print("FILE:", source.name)
    print("CHECKSUM:", checksum)
    print()

    if not METADATA_FILE.exists():
        print("STATUS: NEW")
        print("ACTION: NORMALIZE")
        return

    found = None

    with METADATA_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue

            record = json.loads(line)

            if record.get("checksum") == checksum:
                found = record
                break

    if found:
        print("STATUS: ALREADY_PROCESSED")
        print("ACTION: REUSE_NORMALIZED_DOCUMENT")
        print("DOCUMENT_ID:", found["document_id"])
        print("NORMALIZER:", found["normalizer"]["name"])
        print("NORMALIZER_VERSION:", found["normalizer"]["version"])
        print("NORMALIZED_FORMAT:", found["normalized_format"])
    else:
        print("STATUS: NEW_DOCUMENT")
        print("ACTION: NORMALIZE")


if __name__ == "__main__":
    main()

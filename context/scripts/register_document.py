from pathlib import Path
from datetime import datetime, timezone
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
        print("USO: python register_document.py <archivo>")
        sys.exit(1)

    source = Path(sys.argv[1]).expanduser().resolve()

    if not source.is_file():
        print("ERROR: archivo no encontrado")
        sys.exit(2)

    checksum = sha256_file(source)

    record = {
        "document_id": f"sha256:{checksum}",
        "source": str(source),
        "filename": source.name,
        "format": source.suffix.lower().lstrip("."),
        "size_bytes": source.stat().st_size,
        "checksum": checksum,
        "registered_at": datetime.now(timezone.utc).isoformat(),
        "normalizer": {
            "name": "docling",
            "version": "2.130.0"
        },
        "normalized_format": "markdown",
        "status": "normalized"
    }

    METADATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    with METADATA_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print("==============================================")
    print(" ATLAS — DOCUMENT REGISTRATION")
    print("==============================================")
    print()
    print("STATUS: REGISTERED")
    print("DOCUMENT_ID:", record["document_id"])
    print("FILENAME:", record["filename"])
    print("FORMAT:", record["format"])
    print("SIZE_BYTES:", record["size_bytes"])
    print("CHECKSUM:", record["checksum"])
    print("NORMALIZER:", record["normalizer"]["name"])
    print("NORMALIZER_VERSION:", record["normalizer"]["version"])
    print("NORMALIZED_FORMAT:", record["normalized_format"])
    print("STATUS:", record["status"])
    print()
    print("METADATA_FILE:", METADATA_FILE)


if __name__ == "__main__":
    main()

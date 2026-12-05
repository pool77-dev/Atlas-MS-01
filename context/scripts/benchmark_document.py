from pathlib import Path
from time import perf_counter
import hashlib
import sys

from docling.document_converter import DocumentConverter


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()

    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)

    return h.hexdigest()


def main():
    if len(sys.argv) != 2:
        print("USO: python benchmark_document.py <archivo>")
        sys.exit(1)

    source = Path(sys.argv[1]).expanduser().resolve()

    if not source.is_file():
        print("ERROR: archivo no encontrado")
        sys.exit(2)

    print("==============================================")
    print(" ATLAS — DOCUMENT NORMALIZATION BENCHMARK")
    print("==============================================")
    print()

    print("SOURCE:", source)
    print("SIZE_BYTES:", source.stat().st_size)

    t0 = perf_counter()
    checksum = sha256_file(source)
    t1 = perf_counter()

    print("SHA256:", checksum)
    print("CHECKSUM_SECONDS:", round(t1 - t0, 3))

    print()
    print("=== DOCLING ===")

    converter = DocumentConverter()

    t2 = perf_counter()
    result = converter.convert(source)
    t3 = perf_counter()

    markdown = result.document.export_to_markdown()
    t4 = perf_counter()

    print("CONVERSION_SECONDS:", round(t3 - t2, 3))
    print("MARKDOWN_EXPORT_SECONDS:", round(t4 - t3, 3))
    print("TOTAL_SECONDS:", round(t4 - t2, 3))
    print("MARKDOWN_CHARACTERS:", len(markdown))
    print("DOCUMENT_TYPE:", type(result.document).__name__)

    print()
    print("==============================================")
    print(" BENCHMARK COMPLETE")
    print("==============================================")


if __name__ == "__main__":
    main()

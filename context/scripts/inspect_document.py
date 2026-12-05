from pathlib import Path
import sys

from docling.document_converter import DocumentConverter


def main():
    if len(sys.argv) != 2:
        print("USO: python inspect_document.py <archivo>")
        sys.exit(1)

    source = Path(sys.argv[1]).expanduser().resolve()

    print("==============================================")
    print(" ATLAS — DOCLING DOCUMENT INSPECTION")
    print("==============================================")
    print()
    print("SOURCE:", source)
    print("EXISTS:", source.exists())
    print("IS FILE:", source.is_file())

    if not source.is_file():
        sys.exit(2)

    print()
    print("=== CONVERSION ===")

    converter = DocumentConverter()
    result = converter.convert(source)

    print("STATUS: CONVERSION OK")
    print("DOCUMENT TYPE:", type(result.document).__name__)

    print()
    print("=== MARKDOWN PREVIEW ===")

    markdown = result.document.export_to_markdown()

    print("CHARACTERS:", len(markdown))
    print()
    print(markdown[:3000])

    print()
    print("==============================================")
    print(" INSPECTION COMPLETE")
    print("==============================================")


if __name__ == "__main__":
    main()

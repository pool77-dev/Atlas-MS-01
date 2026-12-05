from pathlib import Path
import re
import sys


def main():
    if len(sys.argv) != 2:
        print("USO: python inspect_chunks.py <markdown>")
        sys.exit(1)

    source = Path(sys.argv[1]).expanduser().resolve()

    if not source.is_file():
        print("ERROR: archivo no encontrado")
        sys.exit(2)

    text = source.read_text(encoding="utf-8")

    lines = text.splitlines()

    print("==============================================")
    print(" ATLAS — CHUNK STRUCTURE INSPECTION")
    print("==============================================")
    print()
    print("FILE:", source)
    print("LINES:", len(lines))
    print("CHARACTERS:", len(text))
    print()

    headings = []

    for i, line in enumerate(lines, start=1):
        match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)

        if match:
            level = len(match.group(1))
            title = match.group(2)

            headings.append((i, level, title))

    print("HEADINGS:", len(headings))
    print()

    for line_number, level, title in headings:
        print(f"L{line_number:03d} | H{level} | {title}")

    print()
    print("==============================================")
    print(" STRUCTURE INSPECTION COMPLETE")
    print("==============================================")


if __name__ == "__main__":
    main()

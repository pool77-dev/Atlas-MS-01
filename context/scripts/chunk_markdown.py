from pathlib import Path
import hashlib
import json
import re
import sys


TARGET_MIN = 800
TARGET_MAX = 1600
PREFERRED_MIN = 1000
PREFERRED_MAX = 1400
HARD_MAX = 2000


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def split_sentences(text: str):
    """
    División conservadora por final de frase.
    No intenta hacer NLP complejo.
    """
    parts = re.split(
        r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑÜ«¿])',
        text.strip()
    )

    return [p.strip() for p in parts if p.strip()]


def split_large_paragraph(paragraph: str):
    """
    Divide un párrafo grande usando frases completas.
    Intenta mantener cada bloque dentro de HARD_MAX.
    """
    sentences = split_sentences(paragraph)

    if not sentences:
        return [paragraph.strip()]

    chunks = []
    current = []

    for sentence in sentences:

        candidate = " ".join(current + [sentence]).strip()

        if current and len(candidate) > HARD_MAX:
            chunks.append(" ".join(current).strip())
            current = [sentence]
        else:
            current.append(sentence)

    if current:
        chunks.append(" ".join(current).strip())

    return chunks


def build_units(text: str):
    """
    Convierte una unidad estructural en párrafos.
    Los párrafos pequeños se mantienen.
    Los párrafos grandes se subdividen por frases.
    """
    paragraphs = [
        p.strip()
        for p in text.split("\n\n")
        if p.strip()
    ]

    units = []

    for paragraph in paragraphs:

        if len(paragraph) <= HARD_MAX:
            units.append(paragraph)
        else:
            units.extend(split_large_paragraph(paragraph))

    return units


def merge_units(units):
    """
    Agrupa unidades semánticas intentando aproximarse
    a 800-1600 caracteres, evitando superar 2000.
    """

    chunks = []
    current = []

    for unit in units:

        if not current:
            current = [unit]
            continue

        current_text = "\n\n".join(current)
        candidate = current_text + "\n\n" + unit

        # Si seguimos dentro del rango objetivo, agrupamos.
        if len(candidate) <= TARGET_MAX:
            current.append(unit)
            continue

        # Si el bloque actual ya es razonable, cerramos.
        if len(current_text) >= TARGET_MIN:
            chunks.append(current_text.strip())
            current = [unit]
            continue

        # Si todavía es pequeño pero añadir la unidad
        # supera TARGET_MAX, cerramos para preservar estructura.
        chunks.append(current_text.strip())
        current = [unit]

    if current:
        chunks.append("\n\n".join(current).strip())

    return chunks


def create_chunks(markdown: str):
    """
    Detecta encabezados Markdown y genera chunks estructurales.
    """
    lines = markdown.splitlines()

    sections = []

    current_heading = None
    current_lines = []

    def flush():
        nonlocal current_lines

        content = "\n".join(current_lines).strip()

        if content:
            sections.append({
                "heading": current_heading,
                "text": content,
            })

        current_lines = []

    for line in lines:

        match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)

        if match:
            flush()
            current_heading = match.group(2).strip()

        else:
            current_lines.append(line)

    flush()

    final_chunks = []

    for section in sections:

        heading = section["heading"]
        text = section["text"]

        units = build_units(text)

        merged = merge_units(units)

        for chunk_text in merged:

            final_chunks.append({
                "heading": heading,
                "text": chunk_text,
            })

    return final_chunks


def main():

    if len(sys.argv) != 2:
        print("USO: python chunk_markdown.py <markdown>")
        sys.exit(1)

    source = Path(sys.argv[1]).expanduser().resolve()

    if not source.is_file():
        print("ERROR: archivo no encontrado")
        sys.exit(2)

    markdown = source.read_text(encoding="utf-8")

    chunks = create_chunks(markdown)

    output_dir = Path("context/storage/normalized")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / (
        source.stem + ".chunks.json"
    )

    document_id = "sha256:" + sha256_text(markdown)

    result = {
        "version": 1,
        "document_id": document_id,
        "source": {
            "filename": source.name,
            "format": "markdown",
        },
        "chunking_policy": {
            "target_min": TARGET_MIN,
            "target_max": TARGET_MAX,
            "preferred_min": PREFERRED_MIN,
            "preferred_max": PREFERRED_MAX,
            "hard_max": HARD_MAX,
            "strategy": "structure_then_semantic_then_size",
        },
        "chunks": [],
    }

    for index, chunk in enumerate(chunks):

        text = chunk["text"]

        result["chunks"].append({
            "chunk_id": (
                document_id
                + ":chunk:"
                + str(index).zfill(4)
            ),
            "document_id": document_id,
            "index": index,
            "heading": chunk["heading"],
            "text": text,
            "source": {
                "filename": source.name,
                "format": "markdown",
            },
            "location": {
                "page": None,
                "section": chunk["heading"],
            },
            "metadata": {
                "language": None,
                "project": None,
                "tags": [],
            },
            "checksum": sha256_text(text),
        })

    output_path.write_text(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8",
    )

    print("==============================================")
    print(" ATLAS — CHUNKING V1")
    print("==============================================")
    print()
    print("SOURCE:", source)
    print("CHARACTERS:", len(markdown))
    print("CHUNKS:", len(result["chunks"]))
    print("OUTPUT:", output_path)
    print()
    print("POLICY:")
    print("  TARGET:    800-1600")
    print("  PREFERRED: 1000-1400")
    print("  HARD MAX:  2000")
    print()

    oversized = 0
    undersized = 0

    for chunk in result["chunks"]:

        size = len(chunk["text"])

        if size > HARD_MAX:
            oversized += 1

        if size < TARGET_MIN:
            undersized += 1

        heading = chunk["heading"] or "(SIN ENCABEZADO)"

        print(
            f"[{chunk['index']:03d}] "
            f"{size:5d} chars | "
            f"{heading}"
        )

    print()
    print("OVERSIZED:", oversized)
    print("UNDERSIZED:", undersized)
    print()

    if oversized == 0:
        print("HARD MAX CHECK: PASS")
    else:
        print("HARD MAX CHECK: REVIEW")

    print()
    print("==============================================")
    print(" CHUNKING V1 COMPLETE")
    print("==============================================")


if __name__ == "__main__":
    main()

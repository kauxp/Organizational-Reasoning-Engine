import logging
import re
from pathlib import Path

from app.connectors import identifiers
from app.schemas import Document

logger = logging.getLogger(__name__)
WIKI_DIR = Path(__file__).parent.parent.parent / "data" / "wiki"


def _slug(header: str) -> str:
    text = re.sub(r'^#+\s+', '', header).strip()
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')[:40]


def _split_sections(content: str) -> list[tuple[str, str]]:
    parts = re.split(r'\n(?=## )', content.strip())
    if len(parts) <= 1:
        return [('full', content)]
    return [(_slug(p.split('\n')[0]), p) for p in parts if p.strip()]


def _section_title(text: str) -> str:
    first_line = text.split('\n')[0]
    return re.sub(r'^#+\s+', '', first_line).strip()


async def fetch_documents() -> list[Document]:
    docs = []
    for md_file in sorted(WIKI_DIR.glob("*.md")):
        content = md_file.read_text(encoding="utf-8")
        sections = _split_sections(content)
        for slug, text in sections:
            doc_id = f"notion-{md_file.stem}-{slug}" if len(sections) > 1 else f"notion-{md_file.stem}"
            docs.append(Document(
                id=doc_id,
                content=text,
                source="notion",
                metadata={
                    "filename": md_file.name,
                    "topic": md_file.stem,
                    "section": slug,
                    "section_title": _section_title(text),
                    **identifiers.extract(text),
                },
            ))
    logger.info("Notion connector loaded %d sections from %d files", len(docs), sum(1 for _ in WIKI_DIR.glob("*.md")))
    return docs

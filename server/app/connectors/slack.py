import json
import logging
from pathlib import Path

from app.connectors import identifiers
from app.schemas import Document

logger = logging.getLogger(__name__)
DATA_FILE = Path(__file__).parent.parent.parent / "data" / "slack_qa.json"


async def fetch_documents() -> list[Document]:
    with DATA_FILE.open() as f:
        threads = json.load(f)
    docs = []
    for thread in threads:
        content = f"[Slack #{thread['channel']}] Q: {thread['question']}\nA: {thread['answer']}"
        docs.append(Document(
            id=f"slack-{thread['id']}",
            content=content,
            source="slack",
            metadata={
                "channel": thread["channel"],
                "tags": ", ".join(thread.get("tags", [])),
                "thread_id": thread["id"],
                **identifiers.extract(content),
            },
        ))
    logger.info("Slack connector loaded %d threads", len(docs))
    return docs

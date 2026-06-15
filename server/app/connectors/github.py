import json
import logging
import re
from pathlib import Path

from app.connectors import identifiers
from app.schemas import Document

logger = logging.getLogger(__name__)
DATA_DIR = Path(__file__).parent.parent.parent / "data"

_COMMIT_TYPE_RE = re.compile(r'^(fix|feat|hotfix|chore|release|refactor|test|perf|docs|style|ci|build)[\(:!]')


def _commit_type(message: str) -> str:
    m = _COMMIT_TYPE_RE.match(message.lower())
    return m.group(1) if m else "other"


async def fetch_documents() -> list[Document]:
    docs = []

    with (DATA_DIR / "commits.json").open() as f:
        for commit in json.load(f):
            files = commit.get("files_changed", [])
            content = (
                f"[commit {commit['hash'][:8]}] {commit['message']}\n"
                f"Author: {commit['author']} | Date: {commit['date']} | Service: {commit.get('service', 'unknown')}\n"
                f"Files changed: {', '.join(files)}"
            )
            docs.append(Document(
                id=f"git-{commit['hash'][:12]}",
                content=content,
                source="github",
                metadata={
                    "author": commit["author"],
                    "service": commit.get("service", ""),
                    "date": commit["date"],
                    "commit_type": _commit_type(commit["message"]),
                    "files_changed": ", ".join(files),
                    "commit_hashes": commit["hash"][:12],
                    **identifiers.extract(content),
                },
            ))

    with (DATA_DIR / "issues.json").open() as f:
        for issue in json.load(f):
            content = (
                f"[{issue['id']}] {issue['title']}\n"
                f"Status: {issue['status']} | Owner: {issue['owner']} | Priority: {issue['priority']}\n"
                f"Description: {issue['description']}\n"
                f"Comments: {' | '.join(issue.get('comments', []))}"
            )
            docs.append(Document(
                id=f"issue-{issue['id']}",
                content=content,
                source="github",
                metadata={
                    "issue_id": issue["id"],
                    "title": issue["title"],
                    "status": issue["status"],
                    "priority": issue["priority"],
                    "owner": issue["owner"],
                    "service": issue.get("service", ""),
                    **identifiers.extract(content),
                },
            ))

    logger.info("GitHub connector loaded %d documents (commits + issues)", len(docs))
    return docs

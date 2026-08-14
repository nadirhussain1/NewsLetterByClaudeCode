#!/usr/bin/env python3
"""
Create a Google Doc from a text/markdown-lite file.

Usage:
    python tools/create_google_doc.py --title "AI Roundup - 2026-08-14" --body .tmp/newsletter_draft.md

Supports minimal markdown in the body: lines starting with "# " become Heading 1,
"## " becomes Heading 2. Everything else is inserted as plain paragraph text.

Prints the resulting doc's URL to stdout on success.
"""
import argparse
from pathlib import Path

from googleapiclient.discovery import build

from google_auth import get_credentials

SCOPES = ["https://www.googleapis.com/auth/documents"]


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", required=True, help="Title of the new Google Doc")
    parser.add_argument("--body", required=True, help="Path to a text/markdown-lite file with the doc content")
    return parser.parse_args()


def build_requests(text):
    insert_requests = []
    style_requests = []
    index = 1
    for line in text.split("\n"):
        if line.startswith("## "):
            content, style = line[3:] + "\n", "HEADING_2"
        elif line.startswith("# "):
            content, style = line[2:] + "\n", "HEADING_1"
        else:
            content, style = line + "\n", None

        insert_requests.append({"insertText": {"location": {"index": index}, "text": content}})
        if style:
            style_requests.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": index, "endIndex": index + len(content)},
                    "paragraphStyle": {"namedStyleType": style},
                    "fields": "namedStyleType",
                }
            })
        index += len(content)
    return insert_requests + style_requests


def main():
    args = parse_args()
    text = Path(args.body).read_text()

    creds = get_credentials(SCOPES)
    service = build("docs", "v1", credentials=creds)

    doc = service.documents().create(body={"title": args.title}).execute()
    doc_id = doc["documentId"]

    service.documents().batchUpdate(
        documentId=doc_id, body={"requests": build_requests(text)}
    ).execute()

    print(f"https://docs.google.com/document/d/{doc_id}/edit")


if __name__ == "__main__":
    main()

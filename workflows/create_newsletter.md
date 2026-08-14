# Workflow: Create AI/Tech Newsletter

## Objective
Produce one AI/tech news roundup and deliver it as a Google Doc, run on demand (no fixed schedule).

## Required inputs
- None required from the user by default. Optionally the user may specify:
  - A lookback window (default: 24 hours)
  - A different feed list (default: `tools/feeds.json`)

## Steps

1. **Fetch raw items** — run the tool, do not scrape manually:
   ```
   python tools/fetch_rss.py --hours 24 --output .tmp/articles.json
   ```
   This reads `tools/feeds.json` and writes normalized items (source, title, link, published, summary) to `.tmp/articles.json`. It skips unreachable feeds with a warning rather than failing the whole run — check stderr for skipped feeds and mention them to the user if the list looks thin.

2. **Curate and draft (agent reasoning, not a tool)** — read `.tmp/articles.json` and:
   - Drop duplicates/near-duplicates (same story covered by multiple sources)
   - Select the most newsworthy ~8-12 items for an AI/tech audience
   - Group into a few sections (e.g. "Top Stories", "Also Notable")
   - Write a 1-2 sentence summary per item in your own words (do not just copy the RSS summary verbatim), with the source name and link
   - Write the draft as markdown-lite to `.tmp/newsletter_draft.md`, using `# ` for the newsletter title and `## ` for section headers (the doc tool renders these as Heading 1 / Heading 2)

3. **Publish to Google Docs**:
   ```
   python tools/create_google_doc.py --title "AI/Tech Roundup - <YYYY-MM-DD>" --body .tmp/newsletter_draft.md
   ```
   First run will open a browser for Google OAuth consent (requires `credentials.json` in project root) and cache a token in `token.json`. The command prints the resulting Doc URL — share that URL with the user as the deliverable.

## Output
A Google Doc URL containing the finished newsletter. That URL is the deliverable; files under `.tmp/` are intermediates and can be deleted/regenerated.

## Edge cases / things learned
- If most/all feeds fail (e.g. no network), stop and tell the user rather than publishing an empty doc.
- If fewer than ~5 usable items survive curation, say so — don't pad with filler to hit a target count.
- Anthropic has no discoverable public RSS feed (checked `/rss.xml`, `/news/rss.xml`, `/feed.xml` — all 404); it was removed from `tools/feeds.json` rather than left permanently failing. Re-check periodically if this matters to the user.
- (Update this section as new quirks are discovered — rate limits, feeds that need different parsing, etc.)

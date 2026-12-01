# Research Wiki — Claude Code adapter

This project has a persistent, LLM-maintained research wiki attached at `research-wiki/`.

**Read the constitution first:** `research-wiki/.schema/RESEARCH_WIKI.md` (and `idea/llm-wiki.md`
for the origin of the pattern). Follow it for every wiki operation.

## Quick rules
- `research-wiki/raw/` is immutable — never edit or delete files there.
- You own `research-wiki/wiki/` — create, update, cross-link, and lint pages.
- Every factual claim must cite raw sources. Track contradictions explicitly.
- After any ingest: update affected pages, regenerate `wiki index`, append `wiki log ingest "…"`.
- After a good query answer: file it as a page in `wiki/syntheses/` and log it.

## CLI
The toolkit is at `kit/bin/wiki` (or installed into your project by `kit/install.sh`).
Example: `python3 kit/bin/wiki --root . search "claim keywords"`.

Use `wiki new`, `wiki search`, `wiki index`, `wiki lint`, `wiki stats`, `wiki log`,
`wiki validate` as described in the constitution. Read pages before editing them.

When in doubt about emphasis or classification, ask the human.

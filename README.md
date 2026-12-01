# Research Wiki Kit

A portable, LLM-maintained research wiki — implements the pattern in `idea/llm-wiki.md`.
Optimized for research: immutable raw sources, provenance-tracked pages, claim/contradiction
tracking, an evolving thesis, and open questions that drive the work forward.

Attach it to any research project in one command.

```
bash kit/install.sh /path/to/your/project
```

## What it is

Most LLM + document workflows are RAG: retrieve chunks at query time, re-derive answers
every time. Nothing compounds. This kit is different: the LLM **incrementally builds and
maintains a persistent wiki** of markdown files between you and your raw sources. Knowledge
is compiled once and kept current — cross-references, contradictions, and synthesis are
already there.

Three layers:

| Layer | Path | Owner | Rule |
|---|---|---|---|
| Raw sources | `research-wiki/raw/` | You | Immutable — never edit or delete |
| Wiki | `research-wiki/wiki/` | LLM | Pages you read; pages the LLM writes |
| Schema | `research-wiki/.schema/` | Both | Constitution + agent adapters |

Page types: `source`, `entity`, `concept`, `claim`, `thesis`, `question`, `synthesis`.
Every factual claim cites raw sources. Contradictions are tracked explicitly, never silently
overwritten.

## Quick start

```bash
# 1. Attach the kit to your project
bash kit/install.sh /path/to/your/project

# 2. Drop source documents into
#    /path/to/your/project/research-wiki/raw/

# 3. Point your LLM agent at
#    /path/to/your/project/research-wiki/.schema/RESEARCH_WIKI.md
#    (plus CLAUDE.md for Claude Code or AGENTS.md for Codex)

# 4. Use the CLI
python3 /path/to/your/project/research-wiki/bin/wiki --root /path/to/your/project stats
python3 .../bin/wiki --root /path/to/your/project search "your query"
python3 .../bin/wiki --root /path/to/your/project new source my-paper-2024
```

## CLI reference

```
wiki init <root>            # scaffold a research wiki in a project
wiki new <type> <slug>      # scaffold a page from a template
wiki search <query> [--limit N]   # TF-IDF ranked search over wiki pages
wiki stats                  # page/word counts, orphans, broken links
wiki lint [--fail-on-issues]      # broken links, orphans, frontmatter, hygiene
wiki index                  # regenerate index.md from pages
wiki log <action> <msg>     # append timestamped entry to log.md
wiki validate               # CI-friendly full validation (exit nonzero on fatal issues)
```

Global option `--root <dir>` points at the project root containing `research-wiki/`
(default `.`).

## Research workflows

**Ingest** — read a raw source, write `wiki/sources/<slug>.md`, create/update claim pages
for each non-trivial claim, link contradictions bidirectionally (`contradicts:`), update
affected entities/concepts/thesis, regenerate `index.md`, log the ingest.

**Query** — `wiki search` to find pages, read them, synthesize with citations. File good
answers as pages in `wiki/syntheses/` so explorations compound.

**Lint** — `wiki lint` + `wiki stats`, then check for: unlinked contradictions, stale
claims, orphan pages, concepts without their own page, data gaps. Log the lint pass.

**Thesis** — after ingests that change the big picture, update `wiki/thesis/thesis.md`
(v0.1 → v0.2 → …). Never delete contradicting evidence — track it explicitly.

## Project layout (inside your project)

```
research-wiki/
├── raw/                    # your immutable sources (.md/.txt/.pdf/...)
├── wiki/
│   ├── index.md            # content catalog — regenerate with `wiki index`
│   ├── log.md              # append-only chronological record
│   ├── sources/            # one page per ingested source
│   ├── entities/           # people, orgs, systems, places
│   ├── concepts/           # ideas, methods, theories, terms
│   ├── claims/             # tracked, evidence-backed assertions
│   ├── thesis/             # thesis.md — evolving central synthesis
│   ├── questions/          # open research questions
│   └── syntheses/          # filed answers from queries/analyses
├── .schema/
│   ├── RESEARCH_WIKI.md    # agent constitution
│   └── adapters/
│       ├── CLAUDE.md       # Claude Code instructions
│       └── AGENTS.md       # Codex / other agents
├── bin/
│   └── wiki                # the CLI (copied here by install.sh)
└── templates/              # page templates (source, claim, thesis, …)
```

## Design principles

- **Never edit `raw/`** — it is your source of truth.
- **Every factual claim cites a raw source** — no fabricated quotes or page numbers.
- **Track contradictions explicitly** — never silently overwrite older claims.
- **Regenerate `index.md` and append to `log.md` after every ingest.**
- **File good query answers back into the wiki** — knowledge compounds.
- **Ask the human** when unsure about emphasis or classification.

## Requirements

Python 3.8+. PyYAML (optional — a built-in fallback parser is used if PyYAML is missing).

## License

This kit is a template for your own research wikis. Copy, adapt, and extend it as your
domain requires — the `idea/llm-wiki.md` note is intentional: the directory structure,
page formats, and tooling are all optional and modular.

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Quartz-based static wiki for organizing AI and financial knowledge. The wiki is deployed to Netlify at https://ore-wiki.netlify.app and focuses on ORE (Open Source Risk Engine) documentation, pricing models, and financial concepts.

## Common Commands

### Development
```bash
npm install          # Install dependencies (requires Node.js 22+)
npm run build        # Build all enabled languages into public/<lang>/
npm run build:ko     # Build Korean only (content/ko -> public/ko)
npm run build:en     # Build English only (content/en -> public/en)
npm run serve        # Build all languages and serve at http://localhost:8080
npm run check        # Typecheck and format check
npm run format       # Format with Prettier
```

### Deployment
- **Automatic**: Push to GitHub triggers Netlify build
- **Manual**: `npx netlify deploy --prod --dir=public`

## Wiki Architecture

### Content Schema (defined in `content/AGENTS.md`)

The wiki follows a strict page structure:

| Directory | Page Type | Purpose |
|-----------|-----------|---------|
| `summaries/` | Summary | Key content of a single source document |
| `concepts/` | Concept | Cross-document topic synthesis |
| `explorations/` | Exploration | Saved query results, analyses, comparisons |
| `sources/` | Source | Original documents (.md or .json) |
| `sources/images/` | Images | Extracted images from documents |

### Special Files
- `index.md` — Catalog of every page with one-line summaries (auto-maintained)
- `log.md` — Chronological record of operations (append-only)
- `glossary.md` — Term definitions
- `AGENTS.md` — Schema definition (read this before adding content)

### Content Conventions
- **Wikilinks**: Use `[[path/to/page]]` format for internal links
- **No YAML frontmatter** in generated content (managed by code)
- **Kebab-case filenames**: `bond-valuation-methods.md`
- **One topic per page**: Keep pages focused

### Page Format Examples

**Summary Page** (`summaries/products.md`):
```markdown
---
doc_type: pageindex
full_text: sources/products.json
---

# Title

Content extracted from source...
```

**Concept Page** (`concepts/pricing-models.md`):
```markdown
---
sources: [summaries/products.md]
brief: "Brief description"
---

# Title

Cross-document synthesis with [[wikilinks]].
```

**Exploration Page** (`explorations/bond-valuation-methods.md`):
```markdown
---
query: "Original query text"
---

Analysis results with sources cited.
```

## Adding Content

Use the `wiki-page-creator` skill (`/skill wiki-page-creator` or implicit when user mentions creating wiki content):

1. Skill determines page type (summary/concept/exploration)
2. Creates page in correct directory with proper format
3. Updates `index.md` with one-line summary
4. Appends entry to `log.md` with timestamp

**Manual workflow** (if not using skill):
1. Read `AGENTS.md` for schema
2. Check existing pages to avoid duplicates
3. Create page with proper frontmatter and wikilinks
4. Update `index.md` and `log.md`

## Multi-language Architecture (i18n)

The wiki uses a multi-build Quartz setup with language-prefixed URLs (`/ko/`, `/en/`, and future `/vi/`):
- `quartz.i18n.ts` — Central language registry (`ko`, `en`, and pre-configured `vi` with `enabled: false`)
- `scripts/build-i18n.mjs` — Builds each enabled language from `content/<lang>/` into `public/<lang>/` and generates root redirect (`public/index.html` and `public/_redirects`) to `/ko/`
- `quartz/components/LanguageSwitcher.tsx` — Sidebar language switcher linking equivalent slugs across languages (falling back to `/<lang>/` if a page is not yet translated)
- `content/sources/`, `content/AGENTS.md`, `content/log.md` — Shared across all languages

### Adding a New Language (e.g., Vietnamese `vi`)
1. Create `content/vi/` mirroring `content/ko/` (or `content/en/`) with matching filenames/slugs.
2. In `quartz.i18n.ts`, set `enabled: true` for the `vi` entry (`locale: "vi-VN"`, `label: "Tiếng Việt"`).
3. Run `npm run build` — `/vi/` will be built automatically and appear in the language switcher.

## Configuration Files

| File | Purpose |
|------|---------|
| `quartz.i18n.ts` | Language definitions, default language, enabled languages |
| `quartz.config.ts` | Quartz settings (reads active language via `QUARTZ_LANG`) |
| `quartz.layout.ts` | Layout configuration (includes `LanguageSwitcher`) |
| `scripts/build-i18n.mjs` | Multi-language build and local preview script |
| `netlify.toml` | Netlify build settings (Node 22, `npm run build`) |
| `package.json` | Dependencies and npm scripts |

### Key Quartz Settings
- **Locales**: `ko-KR` (`/ko/`), `en-US` (`/en/`), future `vi-VN` (`/vi/`)
- **Ignored paths**: `private`, `templates`, `.obsidian`, `log.md`, `AGENTS.md`
- **Theme**: Custom colors for light/dark modes
- **Plugins**: Table of Contents, LaTeX (katex), Syntax Highlighting, Description

## Code Architecture

### Quartz Structure
- `quartz/` — Quartz framework source (don't modify unless customizing)
- `quartz/cfg` — Configuration schemas
- `quartz/plugins` — Transformers, filters, emitters
- `quartz/bootstrap-cli.mjs` — CLI entry point

### Custom Components
- `.claude/skills/wiki-page-creator/` — Skill for creating wiki pages
- `.claude/skills/wiki-page-creator/SKILL.md` — Skill definition

## Testing & Verification

After adding content:
```bash
npm run build    # Verify build succeeds
npm run serve    # Preview at http://localhost:8080
```

Check that:
- New page appears in navigation
- Wikilinks resolve correctly
- Page renders without errors

## Troubleshooting

### Build fails
- Check for invalid markdown syntax
- Verify wikilinks point to existing pages
- Ensure no YAML frontmatter in generated content (unless required)

### Netlify deployment fails
- Check `netlify.toml` NODE_VERSION matches local (20)
- Verify build command: `npx quartz build`
- Check `public/` directory is gitignored

### Missing wikilinks
- Use `[[path/to/page]]` format (relative paths work)
- Verify target page exists in `content/`

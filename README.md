# jstack

<div align="center">

![Made by Joe](https://img.shields.io/badge/Made%20by-Joe-red?style=for-the-badge)
![Agent Skills](https://img.shields.io/badge/Agent-Skills-orange?style=for-the-badge)
![Project Local](https://img.shields.io/badge/Scope-Project%20Only-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)

[![Checks](https://github.com/joeconstanti/jstack/actions/workflows/check.yml/badge.svg)](https://github.com/joeconstanti/jstack/actions/workflows/check.yml)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

---

**Seventeen focused workflows for code, design and knowledge work with agents. Install inside a project. Keep the same habits across stacks and tools.**

[Commands](#commands) • [Quick Start](#quick-start) • [Agent Support](#agent-support) • [Report Bug](https://github.com/joeconstanti/jstack/issues)

</div>

## Features

<div align="center">

| Feature | What it does |
|---------|--------------|
| **Project-only installation** | Writes inside an explicitly selected Git repository; refuses global destinations |
| **Shared skill source** | Canonical `.agents/skills/` files with provider discovery links and command adapters |
| **Seventeen focused commands** | Research, write, design, maintain and verify scoped work |
| **Stack discovery** | Reads project docs, scripts, lockfiles and CI rather than assuming a framework |
| **Existing tools respected** | Reuses local Claude SEO and Impeccable installations |
| **Reviewable updates** | Dry runs, file hashes, collision checks and a scoped uninstall |
| **Evidence-based results** | Separates build success, rendered behavior, pushed code and deployed outcomes |

</div>

## Commands

| Command | Outcome | Side effects |
|---------|---------|--------------|
| `/grill [idea]` | Test a plan through questions, examples and explicit decisions | Interview in chat; no implementation or document edits |
| `/grill-with-docs [idea]` | Test a plan while recording agreed terms and significant choices | Local glossary and ADR edits; no implementation |
| `/start [idea]` | Codebase inspection, onboarding questions and a prototype plan | Starter scaffold where needed and a root `PLAN.md` with parallel tasks |
| `/research [question]` | Cited synthesis or decision brief with source limitations and tradeoffs | Reads sources; saves only when requested or required by project workflow |
| `/write [artifact]` | Draft or revise proposals, reports, documentation and other prose | Requested draft/file edits; no sending or publishing |
| `/design [target]` | Visual direction or critique for interfaces, presentations and documents | Findings/brief; artifact edits only when requested |
| `/pull` | Fetch main and integrate it safely into the current branch | Local Git history; no push |
| `/audit [url]` | Run the relevant [Claude SEO](https://github.com/AgriciDaniel/claude-seo) audit and prioritize findings | Local reports; no automatic site fixes |
| `/edit [route]` | Enter [Impeccable Live Mode](https://github.com/pbakaus/impeccable) in the shared app preview | Local app/helper processes and requested source edits |
| `/preview [route]` | Start or reuse this checkout's server and open its app preview | Local development process |
| `/pr` | Topic branch, scoped commit, push and a problem-first PR; babysits it on request | Publishes a topic branch and PR; no merge |
| `/push` | Commit scoped work and push directly to main (typed only) | Publishes code; may trigger existing deployment CI |
| `/check` | Run relevant build, lint, syntax and test commands | Local check/build output |
| `/review [target]` | Review code, designs or documents with evidence for each finding | Findings only |
| `/verify [route]` | Check rendered routes or final documents and presentations | Local browser or artifact evidence |
| `/doctor` | Diagnose installation integrity and report optional workflow readiness separately | Read-only diagnostics |
| `/update-skills` | Review and apply a project-local jstack update (typed only) | Managed skill files; retains local project config |

Commands are agent instructions, not new shell executables. **Codex uses `$pull`,
`$audit`, `$edit`, and so on.** Slash syntax varies by client; see Agent Support.
An agent may also discover and use the relevant skill from a natural-language
request, except `/push` and `/update-skills`: those fire only when typed
(`disable-model-invocation` for Claude Code and Cursor, `agents/openai.yaml`
policy for Codex). Publishing still requires the user's explicit intent.

Multi-part reviews and verification map requested outcomes to evidence. Shared
rules require evidence before speculative patches and revalidation of saved
handoffs. Long tasks reuse existing project notes rather than a new task tracker.

Every skill first reads one shared file, `.agents/jstack/rules.md`. It holds the
context, scope, proof and outcome rules once, so each SKILL.md stays short. Its
proof ladder (stated, cited, ran, observed) is how every skill reports evidence.

`/start` inspects the target folder and asks about unresolved build or rebuild
requirements. It scaffolds a compatible starter where needed, then writes a root
`PLAN.md` with parallel tasks, dependencies and acceptance criteria for the
prototype. Reruns preserve plan progress. See the [starting recipes](skills/start/references/recipes.md).

A typical change can use `/pull` → `/preview` or `/edit` → `/check` → `/review` →
`/verify` → `/pr`. Each workflow also works on its own. `/push` is the direct-main
alternative when explicitly requested. These are separate steps, not an automatic
chain that silently publishes work.

## Design and knowledge work

Start with the outcome you need:

- “Compare these sources and recommend an approach” → `/research`.
- “Turn these notes into a client proposal” → `/write`.
- “Critique this presentation” or “define a visual direction” → `/design`.
- “Find defects in this draft” → `/review`; “check the final export” → `/verify`.

A research brief can feed a proposal or design direction, but each command works
alone. `/design` supports ordinary artifact work without Impeccable; `/edit` is
specifically an Impeccable Live Mode session. Format-specific tools remain optional
and are needed to verify a rendered PDF, slide deck or native document. Missing
renderers are reported as gaps. jstack does not install document runtimes.

Knowledge work can live in a documentation or research repository with no app,
package manager or build. **Installation still requires a Git repository root.**
Commands can answer in chat; private source material should stay in its intended
private destination. Writing a draft does not authorize sending it.

See the [comparison and improvement record](docs/quality.md) for the pinned
upstream research, scoring rubric, limitations and validation cases.

## Technologies Used

<div align="center">

![Markdown](https://img.shields.io/badge/Markdown-000000?style=flat-square&logo=markdown&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white)

</div>

| Technology | Purpose |
|------------|---------|
| **Markdown + SKILL.md** | Portable, readable workflow instructions |
| **Python 3.11+ standard library** | Installer, diagnostics and integration tests; no pip packages needed for jstack |
| **Relative symlinks** | Provider discovery without independent copies drifting |
| **Git** | Repository-root validation and workflow operations |
| **Optional GitHub CLI / connector** | PR creation and remote verification |
| **Optional SEO / Impeccable** | Specialist audit and live editing workflows |

## Project Structure

```text
jstack/
├── skills/                  # Seventeen short SKILL.md workflows
│   └── doctor/scripts/      # Read-only installation diagnostics
├── shared/rules.md          # Context, scope, proof and outcome rules all skills read
├── install.py               # Project-only install / check / uninstall
├── upstream.py              # Imported skill sources and payloads
├── setup-seo.py             # Optional pinned SEO instructions, no runtime setup
├── tests/                   # Installer integration and catalog checks
├── docs/
│   ├── inspiration.md       # Research decisions and upstream sources
│   └── rollout.md           # Initial six-project installation evidence
├── .github/workflows/       # Python test matrix
├── VERSION
└── LICENSE
```

Inside a target project:

```text
.agents/
├── skills/<command>/SKILL.md # Canonical installed skills
└── jstack/
    ├── rules.md             # Shared rules every skill reads first
    ├── manifest.json        # Version + hashes + owned paths
    ├── project.json         # Project-owned optional settings
    └── LICENSE
.claude/skills/<command>     # Links, or existing directory link retained
.cursor/skills/<command>     # Links
.cursor/commands/*.md        # Slash command adapters
.gemini/skills/<command>     # Links
.gemini/commands/*.toml      # Slash command adapters
.opencode/skills/<command>   # Links
.opencode/commands/*.md      # Slash command adapters
```

## Local Development

### Quick Start

Clone jstack **beside your projects**, then name the target repository explicitly:

```sh
git clone https://github.com/joeconstanti/jstack.git
cd jstack
git checkout v0.6.0
python3 install.py install --project /absolute/path/to/your-project --dry-run
python3 install.py install --project /absolute/path/to/your-project
python3 install.py check --project /absolute/path/to/your-project
```

These commands install the reviewed `v0.6.0` source. Omit the checkout to use
the default branch instead.

Reload your coding agent to discover the files. In the target project, invoke
`/doctor` (Codex: `$doctor`), or run the diagnostic directly:

```sh
python3 .agents/skills/doctor/scripts/doctor.py --project .
```

Validate the source catalog without a target project or filesystem writes:

```sh
python3 install.py validate
```

Before a release, run these local checks from the distribution checkout.
The audit validates the bundled catalog and compares its command names and
counts with the README. The suite also checks disposable project installations.

```sh
python3 -m scripts.audit_catalog
python3 -m unittest discover -s tests -v
```

Then check the optional generated Vault note and each project you intend to
report on. Use physical paths without symlink components. Omit `--note` if
unavailable and repeat `--project` for more roots. No projects are discovered
automatically. The audit reads only the note's `repo-sync:start` to
`repo-sync:end` block for comparison. It never fetches, updates or repairs.

```sh
python3 -m scripts.audit_catalog --note "path/to/repo-note.md" \
  --project "/path/to/project one" --project /path/to/project-two
```

For repeated checks, keep a local UTF-8 list with one physical project path
per line. Relative paths start at the list's directory. Spaces inside paths
need no quotes. Blank lines and lines starting with `#` are ignored. An empty
or unreadable list fails the audit. Explicit projects run first.

```sh
python3 -m scripts.audit_catalog --projects-file /path/to/projects.txt --json
```

Save stdout with the release evidence, including when the command exits 1.
Compare `version` and `bundle_sha256` between runs. The digest covers the sorted
standard install records (paths, hashes, executable flags and link targets).
It identifies the bundled payload independently of Git history. Each project's
`manifest_sha256` covers its saved schema 1 `files` records. Whole-directory
links and imports can change this digest. Local edits appear in `integrity`.
The audit needs no manifest migration.

Exit 0 requires successful catalog checks and a `match` for each requested
project. Exit 1 includes `unknown`, `drift` and `review`. A refresh recorded
under `mattpocock/skills` can replace both grill skills and add `/grilling`
and `/domain-modeling`. If these imports are the only difference, keep them
and review the recorded commit separately. The audit cannot authenticate
upstream bytes offline. It still checks the adapters and all saved paths.
A reinstall can fetch new imports even at the same version.

- **Missing** or **locally modified** means a managed path is absent or its
  SHA-256, executable flag, type or link text differs from the saved manifest.
- **Manifest differs from distribution** or **outside distribution** flags
  differences even for intact installs. Refreshed imports can intentionally
  differ from the bundle. Check their recorded revisions. Optional SEO records
  are checked against the manifest only. No upstream freshness is implied.
- **Unknown** means ownership or safety could not be established. **Unmanaged**
  at a required path is a conflict. Unrelated local skill directories are
  listed for information and ignored. Use physical paths for linked roots.
  The standard provider link to `../.agents/skills` is recognised directly.

Review each discrepancy before release. Correct source documentation first,
then regenerate the note separately if authorised and recheck it. Preserve
local edits and confirm ownership before any separately approved upgrade.
Preview the update first (it can fetch imports), then rerun the audit after
the update. `install.py check --project` alone checks the saved installation
without comparing it with this distribution.

Before writing, the installer validates skill names, frontmatter, the 60-line
limit, local reference paths and typed-only policies. Frontmatter uses the small
repository convention: plain `name`, JSON-quoted `description`, and optional
`disable-model-invocation: true`; no YAML package is needed. Command adapters
load canonical skill files rather than copying their instructions.

The installer requires a Git repository root, never a home directory or global
skills folder. It preserves existing guidance, hooks, MCP configuration and other
skills. It checks the entire plan before writing, rejects collisions and modified
managed files, and rolls back file writes on an installation error. Empty parent
directories can remain after rollback or uninstall.

Installation does not commit or push the target project, start a web server,
install app dependencies, configure accounts or activate hooks. Commit the scoped
tooling changes in the target project when you want to share them with teammates.
Keep agent folders and runtime artifacts excluded from website deployment, especially
when FTP or another pipeline uploads the repository root.

### Agent Support

| Agent | Project-local discovery / invocation |
|-------|--------------------------------------|
| **Claude Code** | `.claude/skills/<name>/SKILL.md`; `/pull`, `/audit`, etc. |
| **Codex** | `.agents/skills/<name>/SKILL.md`; `$pull`, `$audit`, etc. |
| **Cursor** | `.cursor/skills/` plus `.cursor/commands/` slash adapters |
| **Gemini CLI** | `.gemini/skills/` plus `.gemini/commands/` TOML slash adapters |
| **OpenCode** | `.opencode/skills/` plus `.opencode/commands/` slash adapters |
| **Other coding agents** | Read the canonical SKILL.md directly, or use their supported project-local skill discovery |

The workflows use ordinary Markdown and adapt to the tools an agent has. This is
portable instruction support. The [v0.5.0 validation report](docs/release-0.5.0.md)
records installed writing-workflow checks for Codex, Claude, Cursor and OpenCode,
plus Gemini's account eligibility blocker. Earlier trials remain in the
[v0.4.0 report](docs/release-0.4.0.md).
These narrow checks do not certify every command or IDE menu/reload behavior.
Doctor reports installation integrity through `ok` and `problems`; its
`workflows` field separately reports whether audit/edit instructions are available.
Runtime readiness remains unverified. Missing optional specialists do not make a
healthy core installation fail.

Native command discovery, reload behavior, hooks and shared preview panes depend on
the agent's version. A client without a preview pane can use an available browser
or local URL; the skill reports that limitation instead of claiming a pane opened.
Symlinks must be supported and retained by your checkout. On Windows, use an
environment with Git symlink support and the required symlink privileges, or WSL.
The installer fails and rolls back if it cannot create the links.

### Specialist Dependencies

`/audit` routes to the installed **AgriciDaniel Claude SEO** skills. Existing
flattened (`.agents/skills/seo/`) and repository-layout
(`.agents/skills/claude-seo/`) installations are retained.

For a project without SEO skills:

```sh
python3 setup-seo.py --project /absolute/path/to/your-project --dry-run
python3 setup-seo.py --project /absolute/path/to/your-project
```

This installs MIT-licensed instructions and tools from commit
`6be93f45064ffbadced572b5d5c95f55fd263af0`, with its license and source record.
Plugin-root tokens in Markdown become project-relative paths. It creates discovery
links, does not overwrite existing SEO installations, and **does not install Python
packages, Chromium, extensions or credentials**. Follow the installed `/seo setup`
workflow when runtime setup is requested. Diagnose with its launcher `doctor --json`.

`/edit` routes to the installed **Impeccable Live Mode** skill and playbook. If absent,
use its versioned project installer from the target repository:

```sh
npx impeccable@4.8.0 install --providers=claude,codex,cursor,gemini,opencode,pi --scope=project --yes
```

Review that upstream installer's proposed changes and resulting diff. It may add
provider hooks and config; these belong to Impeccable's lifecycle, not jstack's
installer. Upstream: [Impeccable](https://github.com/pbakaus/impeccable), Apache-2.0.
Its launcher can download a platform engine on first use. Live Mode needs a local
source app and an actively serviced event loop. Stop and clean up instrumentation
before committing or deploying. jstack never injects Live Mode into production.

## Workflow evaluation

The optional standard-library [probe runner](scripts/probe.py) exercises real
installed skills in disposable Git repositories. It records file/Git invariants,
tool reads and final answers separately from manual semantic judgments. It is
not run by the installer or ordinary CI. See [running evaluations](docs/probes.md)
for commands, permissions, cases and known limitations.

## Customization

Edit `.agents/jstack/project.json` in each target repository. The installer creates
only the minimal defaults and **never overwrites this file on updates or uninstall**.
For example:

```json
{
  "remote": "origin",
  "main_branch": "main",
  "site_url": "https://example.com",
  "dev_command": "npm run dev",
  "preview_url": "http://127.0.0.1:4321",
  "check_commands": ["npm run build", "npm test"]
}
```

The bundled `/grill-with-docs` discovers the existing glossary, context files and ADR layout
from project guidance, including `docs/agents/domain.md` when present. It needs
no setup command. Without an existing convention, it uses `GLOSSARY.md` and
`docs/adr/`, creating files only when there is an agreed term or decision to record.
It preserves existing `CONTEXT.md` names and package-specific layouts. After a
refresh, this command follows the upstream domain-modeling workflow.

These settings are hints for the agent, not shell commands the installer executes.
Keep secrets out of this file. Use project guidance for detailed conventions and
monorepo app selection. The shared skills infer missing settings from the repo;
static sites do not need a package.json or a new toolchain.

### Updates and Removal

Use `/update-skills` to preview and apply a project-local update. It fetches
Matt Pocock's grilling skills and any Claude SEO installation made with
`setup-seo.py` from their upstream default branches, even when the jstack
version stays the same. The preview shows the fetched commits. The applied
commits are saved in `.agents/jstack/manifest.json`.

Upgrading from an older release also refreshes imports with the plain install
command used by earlier versions of `/update-skills`.

```sh
python3 install.py install --project /absolute/path/to/your-project --refresh-imports --dry-run
python3 install.py install --project /absolute/path/to/your-project --refresh-imports
python3 install.py check --project /absolute/path/to/your-project
python3 install.py uninstall --project /absolute/path/to/your-project --dry-run
python3 install.py uninstall --project /absolute/path/to/your-project
```

`/grill` keeps its command name and uses upstream `grill-me`. The refresh also
installs its `grilling` dependency and the `domain-modeling` dependency for
`/grill-with-docs`. Plain installs use the bundled catalog until the first
refresh. Subsequent installs refresh those imports again.

Existing standalone SEO installations and Impeccable use their own update
workflows. The jstack refresh preserves SEO runtime files and setup.

Modified managed files block updates and uninstall so they can be reconciled.
There is no force-overwrite switch. Project config, reports, unrelated tooling and
separately installed SEO/Impeccable dependencies remain after jstack removal.

## Contributing

<div align="center">

![Contributions Welcome](https://img.shields.io/badge/Contributions-Welcome-brightgreen?style=for-the-badge)
[![Issues](https://img.shields.io/badge/Issues-Welcome-red?style=for-the-badge)](https://github.com/joeconstanti/jstack/issues)

</div>

| Step | Action |
|------|--------|
| **Branch** | Use a descriptive branch such as `fix/installer-collision` |
| **Change** | Keep skills concise, stack-aware and faithful to the user's scope |
| **Validate** | Run `python3 -m unittest discover -s tests -v`; skills must stay under 60 lines |
| **PR** | Explain the behavior change and provide actual validation |

Useful contributions include real cross-agent compatibility fixes, better stack
discovery and evidence-backed workflow improvements. Keep platform-specific tools
optional and avoid global installation paths or hidden publishing actions.

## Acknowledgments

<div align="center">

![Composable Workflows](https://img.shields.io/badge/Inspired%20By-Composable%20Workflows-purple?style=flat-square)
![Project Local](https://img.shields.io/badge/Built%20For-Project%20Local%20Agents-blue?style=flat-square)

</div>

- [t3dotgg/tstack](https://github.com/t3dotgg/tstack): focused workflows, composable handoffs and clear publication boundaries.
- [Cursor pstack](https://github.com/cursor/plugins/tree/main/pstack): project evidence, explicit stages and rendered verification before shipping.
- [Matt Pocock's skills](https://github.com/mattpocock/skills): concise composable skills and setup pointers only for genuine dependencies.
- [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo): specialist SEO audit dependency, MIT.
- [pbakaus/impeccable](https://github.com/pbakaus/impeccable): specialist visual editing dependency, Apache-2.0.
- [garrytan/gstack](https://github.com/garrytan/gstack): decision artifacts and explicit workflow handoffs, MIT.
- [leonxlnx/taste-skill](https://github.com/leonxlnx/taste-skill): reference-led visual direction and rendered acceptance, MIT.
- [Made by Joe](https://github.com/madebyjoe/madebyjoe): README structure and presentation reference.

jstack's workflow instructions and installer are original. Upstream dependencies
retain their own licenses; they are not relicensed by jstack. See
[research decisions](docs/inspiration.md) for sources and reuse boundaries.

## License

<div align="center">

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)
[![Open Source](https://img.shields.io/badge/Open%20Source-Yes-green?style=for-the-badge)](https://github.com/joeconstanti/jstack)

</div>

jstack is available under the [MIT License](LICENSE).

---

<div align="center">

[![GitHub stars](https://img.shields.io/github/stars/joeconstanti/jstack?style=social)](https://github.com/joeconstanti/jstack/stargazers)

**Made by [Joe](https://madebyjoe.co)**

[GitHub](https://github.com/joeconstanti/jstack) • [Report Bug](https://github.com/joeconstanti/jstack/issues)

</div>

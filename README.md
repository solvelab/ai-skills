<div align="center">

  # 🧠 AI Skills

  **Personal collection of reusable AI skills and conventions for coding assistants.**

  [![Claude Code](https://img.shields.io/badge/Claude_Code-supported-8A2BE2?logo=anthropic&logoColor=white)](https://claude.ai)
  [![OpenAI Codex](https://img.shields.io/badge/OpenAI_Codex-supported-412991?logo=openai&logoColor=white)](https://openai.com)
  [![Cursor](https://img.shields.io/badge/Cursor-supported-000000?logo=cursor&logoColor=white)](https://cursor.com)
  [![GitHub Copilot](https://img.shields.io/badge/GitHub_Copilot-supported-24292e?logo=github&logoColor=white)](https://github.com/features/copilot)
  [![License](https://img.shields.io/badge/license-MIT-green.svg)](#license)
  [![Version](https://img.shields.io/github/v/tag/solvelab/ai-skills?label=version&color=blue)](CHANGELOG.md)
  [![Install](https://img.shields.io/badge/install-npx%20skills-brightgreen?logo=npm&logoColor=white)](#install)

</div>

Each skill is an instruction file that teaches an AI tool how to perform a specific type of task — like writing documentation, creating commits, or following code conventions.

Supports **Claude Code**, **OpenAI Codex**, **Cursor**, and **GitHub Copilot** from a single source of truth — no duplication.

## Install

Skills follow the open [Agent Skills](https://agentskills.io/specification) standard (`skills/<name>/SKILL.md`), so the [`npx skills`](https://github.com/vercel-labs/skills) CLI installs them for 70+ agents:

```bash
# Interactive: pick skills and agents
npx skills add solvelab/ai-skills

# Everything, for every detected agent (add -g for user-wide)
npx skills add solvelab/ai-skills --all

# Specific skills / specific agents
npx skills add solvelab/ai-skills --skill documentation -a claude-code -a cursor
```

Other ways, in [Setup](docs/en/SETUP.md): the Claude Code plugin marketplace with project auto-install, a one-line terminal install, a manual install per tool, and how to update.

**Claude Code plugins.** The marketplace ships one plugin per domain, plus the full `ai-skills` bundle of all 42 skills. Install only the groups a project needs:

```
/plugin marketplace add solvelab/ai-skills
/plugin install ai-skills-backend@ai-skills     # or any plugin below
```

- `ai-skills-workflow`: `agent-delegation`, `backlog`, `code-locale`, `code-quality`, `conventional-commit`, `execute-backlog`, `lean-code`, `openspec`, `openspec-drivezone`, `terse-response`, `verify-before-claiming`
- `ai-skills-backend`: `backend-resilience`, `log-event-collector`, `observability`, `python-rest-api`
- `ai-skills-testing`: `api-resilience-testing`, `bug-hunter`, `tdd`
- `ai-skills-fivem`: `fivem-fallback`, `fivem-lua`
- `ai-skills-nui`: `fivem-nui-react`
- `ai-skills-frontend`: `react-api-client`, `sprite-animation`, `svg-animation`, `ui-design`
- `ai-skills-game`: `r3f-animation`, `r3f-assets`, `r3f-fundamentals`, `r3f-geometry`, `r3f-interaction`, `r3f-lighting`, `r3f-materials`, `r3f-physics`, `r3f-postprocessing`, `r3f-shaders`
- `ai-skills-assettoserver`: `assettoserver-csp-lua`, `assettoserver-ops`, `assettoserver-plugin`
- `ai-skills-devops`: `helm-migration`, `k8s-tune-resources`
- `ai-skills-docs`: `documentation`
- `ai-skills-tooling`: `claude-statusline`

This list is hand-maintained and mirrors the tree (`generate.sh` derives each plugin's published description from `plugins/<group>/skills/`, checked by `scripts/validate-repo-hygiene.py`); review it when a skill changes category. What each skill triggers on and does: [Skills catalog](docs/en/SKILLS.md).

## Example

After installing, ask your assistant in plain words; the skill loads by its triggers, and this one reads the codebase first:

```
Document this project following the documentation skill.
```

## Development commands

| Command | What it does |
|---|---|
| `./generate.sh` | Regenerates every tool wrapper from `skills/` (CI fails when they are out of sync) |
| `python3 scripts/validate-skills.py` | Skill content checks; 0 findings expected |
| `python3 scripts/selftest-validate-skills.py` | Injects one defect per check and asserts each is detected |
| `python3 scripts/validate-repo-hygiene.py` | No tracked bytecode; published skill counts match the tree |
| `./scripts/validate-rite.sh` | OpenSpec rite gate over every active change |
| `python3 scripts/scan-secrets.py` | Credential scan of the working tree |

## Documentation

| Slot | Where |
|---|---|
| Requirements | [docs/en/REQUIREMENTS.md](docs/en/REQUIREMENTS.md) |
| Setup (install, update, backlog automation) | [docs/en/SETUP.md](docs/en/SETUP.md) |
| Architecture | [docs/en/ARCHITECTURE.md](docs/en/ARCHITECTURE.md) |
| Operation (releases, adding a skill, hooks) | [docs/en/OPERATIONS.md](docs/en/OPERATIONS.md) |
| Skills catalog (a page the map has no slot for) | [docs/en/SKILLS.md](docs/en/SKILLS.md) |
| History | [CHANGELOG.md](CHANGELOG.md) |
| Decisions | not applicable: decisions are OpenSpec changes, archived under `openspec/changes/archive/` |
| API reference | not applicable: the repository publishes no API |
| Security | not applicable: no authentication or inbound traffic; the credential scan is in [Operations](docs/en/OPERATIONS.md) |
| Dated reports | not applicable: measurements live in `research/` |
| Agents | not applicable: no agent-instruction file in this repository |
| Contribution | not applicable: a personal catalog; to add a skill see [Operations](docs/en/OPERATIONS.md#how-to-add-a-new-skill) |

Language: documented in English only, as the repository works today; there is no `pt-BR` mirror.

## License

MIT

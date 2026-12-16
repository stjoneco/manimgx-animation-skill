# AGENTS.md — development instructions

These rules are for agents **developing this repository**. They are not instructions for agents
**using** the installed animation skill: that workflow lives in `skills/manimgx/SKILL.md`, and
you must not mix the two.

## 1. Purpose and boundaries

- This repository is an Agent Skill that turns a request into a planned, mathematically
  checked, inspected and rendered ManimGX MP4.
- The scope is the skill text, its references, templates and examples, its three scripts, the
  installer, the tests and CI. Do not grow it into an app, service or library.
- It is a personal project, maintained on a best-effort basis. Read `PROJECT_STATUS.md` for
  the current state and the priorities the owner has approved.

## 2. Structure and entry points

- `skills/manimgx/SKILL.md`: the skill's entry point, under 500 lines. Detail goes in `references/`.
- `skills/manimgx/references/`: verified guidance; API items are marked *T* (tested) or *D* (documented).
- `skills/manimgx/scripts/`: `doctor.py` (environment check, `--render` smoke videos),
  `validate_scene.py` (static checks), `render_pipeline.py` (draft, inspect, final, manifest).
- `skills/manimgx/examples/`, `templates/`, `tests/`, and `agents/openai.yaml` (Codex metadata).
- `install.py`: copies or links the skill into a host's skills folder.
- `.github/workflows/ci.yml`: install, `doctor.py --render` and pytest on Linux, macOS and Windows.
- Development files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `PROJECT_STATUS.md`, `CONTRIBUTING.md`)
  stay at the repository root, never inside `skills/manimgx/`.

## 3. Hosts and compatibility

- Supported hosts: Claude Code, Antigravity and Codex, plus any Agent Skills runtime with a shell.
- Keep `SKILL.md` frontmatter to plain block YAML with Agent Skills fields only. A test checks this.
- Explain host-specific details (such as `${CLAUDE_SKILL_DIR}`) for every host; no single-host changes.
- ManimGX 0.1.x, tested on 0.1.1. Change the tested version only after checking against an
  installed release, and only when that work is assigned.

## 4. Conventions

- Scenes use `import manimgx as m`. No Manim CE, ManimGL, LaTeX or ffmpeg dependencies.
- Scripts use only the Python standard library (3.10+). Optional tools run through `uv run --with …`.
- No generated media in commits, except small README images in `docs/images/`.
- No secrets or personal data: no keys, tokens, home paths or e-mail addresses.
- Reuse existing scripts, helpers and tests before writing new ones.

## 5. Scope control

- Implement the requested outcome with the simplest maintainable solution.
- Preserve existing functionality unless instructed otherwise.
- Never invent additional product requirements.
- Avoid speculative abstractions, unnecessary infrastructure, excessive documentation and
  unrelated improvements.
- Keep changes focused and reviewable.
- Treat suggestions as suggestions until authorized.
- Never take an investigation request as permission to implement.
- Never take a future roadmap item as an active assignment.
- Do not start research, benchmarking, behavioural experiments or optimization campaigns on
  your own initiative.
- Do not add dependencies without a demonstrated need.
- Report uncertainty honestly. Say what you verified and what you did not.

## 6. Testing and compute budget

Match the checks to the change:

- **Documentation only:** inspect the diff and the references it touches.
- **Small code fix:** run targeted checks that cover the changed behaviour.
- **Rendering change:** one representative low-cost preview, when needed.
- **Broad integration change:** run the relevant existing tests.
- **Full suite and cross-platform checks:** ordinarily rely on CI.
- Don't repeat a successful test unless something relevant has changed since.
- Don't render several animations to verify one small change.
- After two failed attempts at the same problem, reassess the cause before spending more.
- Never use paid external services (for example fal.ai voices) without explicit authorization.

These limits govern repository development; keep the verification the skill itself requires.
Full suite (CI): `uv run --no-project --python 3.14 --with-requirements requirements-dev.txt python -m pytest skills/manimgx/tests -q`.
Cheapest render check: `python3 skills/manimgx/scripts/doctor.py --render`.

## 7. Git, commits and releases

- `main` holds stable, releasable work. It is protected: changes arrive only through pull
  requests that pass the CI checks.
- `dev` is the default working branch for development. External contributions target `dev`.
- Use a temporary branch only when isolation is genuinely needed, and delete it once it is
  integrated. Keep at most three branches on GitHub.
- Reuse existing branches and PRs. Make coherent commits of completed, verified work at
  meaningful points, when authorized. No checkpoint spam or unnecessary PRs.
- Merge `dev` into `main` at release milestones, then fast-forward `dev` to `main`.
- Use semantic versioning. Record every release in `CHANGELOG.md`, and publish approved
  milestones as tagged GitHub Releases.
- Never rewrite shared history or force-push. Keep the `archive/*` tags and all release tags.

## 8. Session startup and handoff

At the start of every session:

1. Read `AGENTS.md`.
2. Read `PROJECT_STATUS.md`.
3. Check the current branch and the working-tree status.
4. Read the current assignment.
5. Open other files only as needed.

At completion, give a concise summary: what changed, how it was verified, what remains, and the
relevant commit IDs.

## 9. Documentation

- Update `PROJECT_STATUS.md` when the project's state changes in a meaningful way. Keep it
  current, not a history log.
- Add an entry to `CHANGELOG.md` for each release.
- Update the README only when user-facing behaviour, installation or requirements change.

## 10. Actions that need the owner's explicit authorization

- Pushing, merging into `main`, tagging or publishing a release.
- Deleting branches, tags or files that hold unique work.
- Changing repository settings or branch protection.
- Adding dependencies, workflows, bots or services.
- Using paid services, running behavioural experiments, or starting large render or test campaigns.
- Publishing research material, or anything that holds personal data.
- Changing the tested ManimGX version or the manifest schema version.

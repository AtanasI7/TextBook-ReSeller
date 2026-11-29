---
name: issue-and-pr
description: Use when drafting a GitHub issue, naming a branch, writing a commit message or opening a pull request for TextBook-ReSeller. Gives the issue format, labels, naming rules and the steps from issue to merge.
---

# Issues, branches, commits and PRs

Everything below is written in English. Talk to Atanas in Bulgarian.

## 1. Issue text

Atanas creates the issue on the GitHub board himself. Give him:

- **Title:** imperative, short, no step number (e.g. `Custom User model with email login and Profile`).
- **Labels:** `stage-N` plus the area: `accounts`, `listings`, `frontend`, `infra`, etc.
- **Body**, in a Markdown code block so he can copy it:

```markdown
## Goal
One or two sentences: what changes and why.

## Tasks
- [ ] Small, concrete task
- [ ] Tests for the new behaviour

## Acceptance criteria
- Observable result someone can check
- `pytest` passes locally and in CI

Related to #<story issue>
```

Keep one issue to one step that fits in one PR.

## 2. Branch

Ask Atanas before creating it. Name: `<type>/<step>-<short-name>`, lowercase with hyphens.

- `feature/2a-custom-user`
- `fix/login-error-format`
- `chore/claude-setup`
- `docs/stage-2-scope`

## 3. Commits

Ask Atanas before committing and show him the diff. Format: Conventional Commits.

- `feat(accounts): add custom User model`
- `test(accounts): cover user manager`
- `docs(readme): explain database reset`
- `chore: add CLAUDE.md`

One logical change per commit. Run `pre-commit run --all-files` and `pytest` before.

## 4. Pull request

- Title: same style as a commit message.
- Body sections: `## Summary`, `## How to test`, then `Closes #<issue>`.
- CI (`lint` + `test`) must be green. `main` is protected, so there is no direct push.
- After merge: switch to `main`, `git pull`, delete the local branch.

# CLAUDE.md

## Agent skills

### Issue tracker

Issues and specs live as GitHub issues on KevinDeBenedetti/dataset-generator, managed with the `gh` CLI. See `.agents/issue-tracker.md`. `TODO.md` is history only: no task, fix or manual step is written there any more (work them with `/next-issue`, not `/next-task`).

### Triage labels

The five default triage roles, each a GitHub label of the same name (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `.agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root, created when first needed. See `.agents/domain.md`.

## Deployment contract

A change that adds a key a deployment must set, stops reading one, or changes a volume, a port or a permission adds its line to **Upgrading** in `docs/production.md`, under the next release's entry, in the same change.

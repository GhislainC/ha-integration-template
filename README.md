# Home Assistant integration template

[![Release](https://img.shields.io/github/v/release/GhislainC/ha-integration-template)](https://github.com/GhislainC/ha-integration-template/releases/latest)
[![Test](https://github.com/GhislainC/ha-integration-template/actions/workflows/test.yaml/badge.svg?branch=main)](https://github.com/GhislainC/ha-integration-template/actions/workflows/test.yaml)
[![Made with Copier](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/copier-org/copier/master/img/badge/badge-grayscale-inverted-border.json)](https://github.com/copier-org/copier)
[![Licence](https://img.shields.io/github/license/GhislainC/ha-integration-template)](LICENSE)

A [Copier](https://copier.readthedocs.io) template for custom integrations of
Home Assistant: a new one starts with its checks, releases, documentation site
and demo instance, and the existing ones stay in step.

You get:

- an integration with a config flow, its texts and a passing test;
- `uv`, `ruff`, `ty` and `prek`;
- VS Code settings, tasks, recommended extensions and debugging;
- GitHub workflows: checks (tests on the oldest supported Home Assistant, hassfest,
  HACS), tests on each new Home Assistant, release zip for the Marketplace,
  release notes,
  pull request labels, documentation on GitHub Pages, an issue when this template
  has a new release;
- if you turn it on, a monthly check by Copilot of what changed in Home
  Assistant, which opens issues for what to adopt or fix;
- a documentation site with [Zensical](https://zensical.org), in English and
  optionally French;
- a README in English and optionally French, which the Marketplace of Home
  Assistant shows in the language of the user from 2027.1;
- `scripts/demo`: a throwaway Home Assistant with a fictional house, and
  screenshots and GIF recordings of it;
- guides for people and coding agents (agent skills in `.claude/skills/`).

See who uses it in [ADOPTERS.md](ADOPTERS.md), and add your integration.

Happy with it? A line in your README is appreciated:

```markdown
Made with [ha-integration-template](https://github.com/GhislainC/ha-integration-template).
```

Or as a badge:

```markdown
[![Made with ha-integration-template](https://img.shields.io/badge/made%20with-ha--integration--template-41BDF5)](https://github.com/GhislainC/ha-integration-template)
```

## Create an integration

```shell
uvx copier copy gh:GhislainC/ha-integration-template ha-my-thing
cd ha-my-thing
git init -b main
uv lock
git add -A
uv run pytest && uv run prek run --all-files
uv run python -m scripts.demo start
```

Then add the brand icons in `custom_components/<domain>/brand/`, publish the
repository and follow [SETUP.md](SETUP.md). With French, translate the sample
`README.fr.md` before publishing.

## Adopt it in an existing integration

From a branch with nothing uncommitted:

```shell
uvx copier copy --overwrite gh:GhislainC/ha-integration-template .
git diff
```

Copier overwrites the shared files. Put your own parts back before committing:
updates keep them afterwards. The files which are the integration itself (code,
tests, documentation, `pyproject.toml`, READMEs) are only created when missing:
delete the samples which you do not want. Updates do not bring back deleted code
and tests, but they create missing documentation pages and READMEs again.

Your `manifest.json` is not changed either, whatever you answer to the
Marketplace questions: add `categories` and `connectivity` by hand, as
*Marketplace* in `CONTRIBUTING.md` explains.

An update does not change your READMEs and installation pages either: describe
the installation from the Marketplace there by hand.

## Update an integration

```shell
uvx copier update --defaults
```

The integration opens an issue when there is a new release. See its
`update-from-template` guide.

## Change the template

Edit under `template/` and open a pull request. The CI generates an integration
in one and in two languages, and checks both.

Updates follow the version tags. Release Drafter keeps a draft release up to
date: publishing it creates the tag.

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Disclaimer

This is an independent project. It is not affiliated with, endorsed by or
supported by Home Assistant, the Open Home Foundation, Nabu Casa or HACS.
Their names and logos belong to their respective owners.

## Licence

[MIT](LICENSE).

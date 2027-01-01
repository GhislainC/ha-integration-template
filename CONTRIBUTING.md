# Contributing

Bug reports, ideas and pull requests are welcome, in English. Before writing a
large change, open an issue to discuss it.

This repository is the template. A problem or an idea which only concerns one
integration belongs to the repository of that integration.

Report a security problem privately, with
[*Report a vulnerability*](https://github.com/GhislainC/ha-integration-template/security/advisories/new),
not in an issue.

## Add your integration

Does your integration use this template? Add it to [ADOPTERS.md](ADOPTERS.md),
as `- [Name](https://...)`, in alphabetical order: the checks verify both. In the
pull request, tick *New adopter*.

## Where things are

- [copier.yml](copier.yml): the questions asked when creating an integration, and
  the files an update leaves alone.
- [template/](template/): what an integration gets. `*.jinja` files and file
  names are rendered; other files are copied as they are. Workflows stay
  unrendered, as `${{ }}` clashes with Jinja.
- [includes/](includes/): text shared by several templates.

## Check a change

You need [uv](https://docs.astral.sh/uv/) and Git. From the root of this
repository, generate an integration in a temporary folder and run its checks:

```shell
sample=$(mktemp -d)/sample
uvx copier copy --defaults --vcs-ref HEAD -d project_name="Sample thing" \
  -d github_owner=example -d author=Example -d description="A sample." \
  -d french_docs=false . "$sample"
(
  cd "$sample" &&
    git init -q && git add -A &&
    uv lock && git add uv.lock &&
    uv run pytest &&
    uv run prek run --all-files --show-diff-on-failure &&
    uv run --group docs zensical build --clean --strict
)
```

Then do it again with `french_docs=true`, and also build the French
documentation there:

```shell
uv run --group docs zensical build --clean --strict -f zensical.fr.toml
```

`--vcs-ref HEAD` takes your uncommitted changes too, new files included.

If you changed `scripts/demo/`, try it in the generated integration:

```shell
uv run python -m scripts.demo start
uv run python -m scripts.demo shots
uv run python -m scripts.demo stop
```

In VS Code, the *Check sample* task generates an integration in `sample/`, then
runs its tests and linters.

The CI does all of this on each pull request, and also runs hassfest.

## Check an update

Integrations update from one version tag to the next, so a change must apply
cleanly to an existing one. Generate one from the last release, commit it, then
update it to your change:

```shell
sample=$(mktemp -d)/sample
uvx copier copy --defaults \
  --vcs-ref "$(git describe --tags --abbrev=0 --match 'v*')" \
  -d project_name="Sample thing" -d github_owner=example -d author=Example \
  -d description="A sample." . "$sample"
git -C "$sample" init -q
git -C "$sample" add -A
git -C "$sample" commit -qm Generate
uvx copier update --defaults --vcs-ref HEAD "$sample"
git -C "$sample" status --short
git -C "$sample" grep --untracked -nE '^(<<<<<<<|>>>>>>>)'
```

The last command prints nothing when there is no conflict.

An update never touches the code and tests of an integration. It creates its
documentation and READMEs when they are missing, but does not change them: see
`_exclude` and `_skip_if_exists` in [copier.yml](copier.yml).

## What a change needs

- One subject per pull request.
- Nothing private or specific to one integration in `template/`.
- Actions pinned to commit SHAs.
- Some files at the root are copies of files in `template/`: change both. The
  list, and how they differ, is in [AGENTS.md](AGENTS.md).

## Pull requests

Pull requests are squash merged. The title becomes the commit title and a line of
the release notes, so say what changes for users. Fill in the template. Only its
*Release notes* section, if it has one, is copied into the release notes.

Each pull request has one label for its type, which sets its section in the
release notes and the next version: `breaking-change` (major version),
`enhancement` (minor version), `bug`, `documentation`, `adopters`, `maintenance`
or `dependencies` (patch version), or `skip-changelog`. The box ticked under
*Type of change* sets it. Only maintainers can edit labels, and a label which
they set wins over the box.

Dependabot cannot follow the template: its pull requests keep their own
description, and `.github/dependabot.yml` sets their label.

The `checks` and `labels` checks must pass before merging.

CodeRabbit reviews the pull requests which change more than Markdown and images,
their Markdown included: a workflow gives them the `agentic-review` label. For a
change too small to need a review, put `@coderabbitai ignore` alone on a line of
the description. A comment `@coderabbitai review` asks for a review.

## AI-assisted contributions

You may use AI tools. The person who submits the change must have reviewed,
understood and tested it, and answers the review. An agent does not open issues
or pull requests, or post comments, unless that person asks for it.

The instructions for coding agents are in [AGENTS.md](AGENTS.md).

## Releasing

For the maintainer. Release Drafter keeps a draft release up to date. Publishing
it creates the version tag, which integrations update to.

## Licence

Contributions are under the [MIT licence](LICENSE) of this repository.

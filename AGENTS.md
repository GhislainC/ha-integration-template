# Instructions for coding agents

A Copier template for Home Assistant custom integrations: see
[README.md](README.md).
[CONTRIBUTING.md](CONTRIBUTING.md) applies to you too: read it before changing
anything.

- `copier.yml`: the questions, and the files an update never touches.
- `template/`: what an integration gets. `*.jinja` files and file names are
  rendered; other files are copied as they are. Keep the workflows unrendered:
  `${{ }}` clashes with Jinja.
- `includes/`: text shared by several templates.

## Check a change

Generate integrations in one and in two languages, in a temporary folder, and run
in each what `.github/workflows/test.yaml` runs:

```shell
uvx copier copy --defaults --vcs-ref HEAD -d project_name="Sample" \
  -d github_owner=example -d author=Example -d description="A sample." \
  -d french_docs=true . /tmp/sample
```

A change must update an existing integration cleanly: try `copier update` there.

## Rules

- Nothing private or specific to one integration in `template/`.
- Never commit to `main`. Commit, push, tag or open pull requests only when
  asked.
- Keep actions pinned to commit SHAs.
- `.coderabbit.yaml`, `.github/release-drafter.yml` and the `pr-labels`,
  `release-drafter` and `home-assistant-changes` workflows are copies of those in
  `template/`: change both. The prompt `.github/home-assistant-changes.md` is
  not a copy. Four differences. A breaking change is a major version here, past 1.0, and a
  minor one in the template, as an integration starts at 0.x. The owner, left
  out of the thanks, is named here and a variable there. Only this repository has
  the `adopters` label, its box and its release notes section. Only its release
  notes invite users to mention the template.

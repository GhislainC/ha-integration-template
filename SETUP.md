# Set up a new repository on GitHub

What files cannot carry. Set `R` to the repository:

```shell
R=OWNER/REPOSITORY
```

## Merging

Squash only, with the pull request title as the commit title. No wiki, no
projects:

```shell
gh api -X PATCH "repos/$R" -F allow_squash_merge=true -F allow_merge_commit=false \
  -F allow_rebase_merge=false -F delete_branch_on_merge=true -F allow_auto_merge=true -F allow_update_branch=true \
  -F has_wiki=false -F has_projects=false \
  -f squash_merge_commit_title=PR_TITLE -f squash_merge_commit_message=BLANK
```

## Labels

```shell
while IFS='|' read -r name colour text; do
  gh label create "$name" -R "$R" --color "$colour" --description "$text" --force
done <<'LABELS'
breaking-change|b60205|Needs action from users
dependencies|0366d6|Dependency updates
maintenance|c5def5|CI, tooling and refactoring
agentic-review|5319e7|Changes more than Markdown: CodeRabbit reviews it
skip-changelog|ededed|Left out of the release notes
LABELS
```

`bug`, `documentation` and `enhancement` exist already.

## Actions

Pin actions to commit SHAs, and allow the one workflow which uses
`pull_request_target`, which public repositories block by default:

```shell
gh api -X PUT "repos/$R/actions/permissions" -F enabled=true -f allowed_actions=all \
  -F sha_pinning_required=true
gh api -X POST "repos/$R/actions/policies" --input - <<'JSON'
{"name": "Allow pull_request_target for PR labels",
 "enforcement": "active",
 "conditions": {"workflow_path": {"include": [".github/workflows/pr-labels.yaml"], "exclude": []}},
 "rules": [{"type": "restrict_action_events", "parameters": {"allowed_events": ["pull_request_target"]}}]}
JSON
```

## Security

Dependabot alerts and fixes, private vulnerability reporting and code scanning:

```shell
gh api -X PUT "repos/$R/vulnerability-alerts"
gh api -X PUT "repos/$R/automated-security-fixes"
gh api -X PUT "repos/$R/private-vulnerability-reporting"
gh api -X PATCH "repos/$R/code-scanning/default-setup" -f state=configured
```

## Rules

Protect `main` (pull request, `checks` and `labels` required) and version tags.
Do this after `checks` and `labels` have run once.

```shell
gh api -X POST "repos/$R/rulesets" --input - <<'JSON'
{"name": "Protect main", "target": "branch", "enforcement": "active",
 "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
 "rules": [
  {"type": "deletion"}, {"type": "non_fast_forward"}, {"type": "required_linear_history"},
  {"type": "pull_request", "parameters": {"required_approving_review_count": 0,
   "dismiss_stale_reviews_on_push": false, "require_code_owner_review": false,
   "require_last_push_approval": false, "required_review_thread_resolution": false,
   "allowed_merge_methods": ["squash"]}},
  {"type": "required_status_checks", "parameters": {"strict_required_status_checks_policy": false,
   "required_status_checks": [{"context": "checks", "integration_id": 15368},
                              {"context": "labels", "integration_id": 15368}]}}
 ]}
JSON
gh api -X POST "repos/$R/rulesets" --input - <<'JSON'
{"name": "Protect version tags", "target": "tag", "enforcement": "active",
 "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
 "rules": [{"type": "deletion"}, {"type": "update"}]}
JSON
```

## Documentation site

GitHub Pages from Actions, deployable from `main` and from version tags:

```shell
gh api -X POST "repos/$R/pages" -f build_type=workflow
gh api -X PUT "repos/$R/environments/github-pages" --input - <<'JSON'
{"deployment_branch_policy": {"protected_branches": false, "custom_branch_policies": true}}
JSON
gh api -X POST "repos/$R/environments/github-pages/deployment-branch-policies" \
  -f name=main -f type=branch
gh api -X POST "repos/$R/environments/github-pages/deployment-branch-policies" \
  -f name='v*' -f type=tag
```

Set the repository's website to the site.

## Elsewhere

- Add a description and topics (`home-assistant`, `hacs`, `custom-component`):
  HACS checks them.
- Enable the repository in [Codecov](https://codecov.io) and
  [CodeRabbit](https://coderabbit.ai) if you use them. CodeRabbit only reviews
  pull requests with the `agentic-review` label: create it (see *Labels*).

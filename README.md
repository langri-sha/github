# github

Reusable workflows and composite actions for GitHub Actions.

[![CI](https://github.com/langri-sha/github/actions/workflows/check.yml/badge.svg)](https://github.com/langri-sha/github/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Workflows

### `check.yml`

Lints, type-checks and tests a repository. Turn on the checks that apply:

```yaml
jobs:
  check:
    uses: langri-sha/github/.github/workflows/check.yml@v0
    with:
      eslint: true
      prettier: true
      typescript: true
      vitest: true
```

| Input                   | Default                    | Description                                      |
| ----------------------- | -------------------------- | ------------------------------------------------ |
| `eslint`                | `false`                    | Run ESLint                                       |
| `prettier`              | `false`                    | Run Prettier                                     |
| `typescript`            | `false`                    | Type-check with TypeScript                       |
| `vitest`                | `false`                    | Run Vitest tests                                 |
| `beachball`             | `false`                    | Check for Beachball change files                 |
| `packages`              | `false`                    | Validate `package.json` files                    |
| `projen`                | `false`                    | Check that projen's output is up to date         |
| `dagger`                | `false`                    | Run the repository's Dagger checks instead       |
| `dagger-scope`          | `false`                    | Select PR checks using rules in `dagger.toml`    |
| `dagger-scope-always`   | `''`                       | Checks to run for every scoped change            |
| `generators`            | `''`                       | Workspace Dagger generators, one per line        |
| `runs-on`               | `ubuntu-latest`            | Runner label for every job                       |
| `dagger-version`        | `''`                       | Dagger version, if it can't be read from modules |
| `posthog-project-token` | `''`                       | Send Dagger traces to PostHog                    |
| `posthog-project-id`    | `''`                       | Link each run to its trace in PostHog            |
| `posthog-host`          | `https://eu.i.posthog.com` | PostHog host traces are sent to                  |
| `posthog-app-host`      | `https://eu.posthog.com`   | PostHog app host trace links point to            |

With `dagger` on, `dagger check` replaces the lint and test jobs, and the other
check inputs only choose which fixes the Renovate post-upgrade job applies. With
`beachball` on as well, the Dagger job first runs
[`actions/merge-base`](actions/merge-base/), which hands the `beachball` module
the merge base and the changed paths. A workspace that lists the `changesets`
module in `dagger.toml` gets the same, and its post-upgrade job writes an empty
change file for Renovate's pull requests. `generators` lists the workspace's own
Dagger generators, one name per line. The post-upgrade job runs them in that
order, after the projen, packages and uv ones and before the change files, so
what they regenerate gets one. It does nothing without `dagger`.

The job runs all the generators a second time with
[`actions/generate`](actions/generate/), and fails instead of committing output
that they change or fail on. Without `dagger`, it synthesizes projen again. To
show the trace link on commits and pull requests, see
[`actions/posthog-trace-status`](actions/posthog-trace-status/).

Set `dagger-scope: true` with the Dagger beta.28 engine or newer to limit PR
checks. Install the [scope module] as `scope` in `dagger.toml` and add the rules
in order. End with a catch-all that selects all checks.

```toml
[modules.scope]
source = "github.com/langri-sha/dagger/scope@<ref>"

[[modules.scope.settings.rules]]
glob = "**/*.md"
affects = { apps = [], checks = ["prettier"] }

[[modules.scope.settings.rules]]
glob = "**"
affects = { apps = ["*"], checks = ["*"] }
```

The workflow reads rules from `dagger.toml` in the tested merge commit's first
parent. Set `dagger-scope-always: lint` when lint should run for every change.
Configured Beachball and Changesets checks are included in every scope. Pushes,
dependency-upgrade PRs, and unresolved scopes run the full suite.

[scope module]: https://github.com/langri-sha/dagger/tree/main/scope

### `packages.yml`

Publishes packages to npm with
[Beachball](https://microsoft.github.io/beachball/) after merging to `main`:

```yaml
jobs:
  publish:
    uses: langri-sha/github/.github/workflows/packages.yml@v0
    with:
      scope: '@langri-sha'
    secrets:
      APP_CLIENT_ID: ${{ secrets.APP_CLIENT_ID }}
      APP_PRIVATE_KEY: ${{ secrets.APP_PRIVATE_KEY }}
```

npm publishing uses trusted publishing, so no npm token is needed. The GitHub
App pushes the release commit and tags; `secrets: inherit` works too.

Both jobs run on `ubuntu-latest`. Set `runs-on` to run them on another runner;
the publish job reads the App's key, so that runner sees it. npm trusted
publishing doesn't support self-hosted runners, so a Beachball release needs a
GitHub-hosted one; Changesets releases publish nothing to npm.

Beachball tags each version as `<name>_v<version>`. To name tags yourself, turn
off Beachball's `gitTags` and set `tag-template`, e.g. `v{version}`. Set
`github-releases: true` to also create a GitHub release for each published
version. Set `build-packages: true` to run each package's `prepublishOnly`
before Beachball publishes any of them, for packages that build against their
siblings' output, such as jsii assemblies.

A repository with a `.changeset/config.json` is released with
[Changesets](https://github.com/changesets/changesets) instead, which ignores
`build-packages`, `github-releases` and `tag-template`. Call the workflow on a
manual dispatch, like the Beachball one; it fails on any branch but the default
one. With change files pending, a run versions the packages, commits the result
to the default branch as `Release packages`, pushes the `vX.Y.Z` tags and
creates a GitHub release with generated notes. With none, it logs that and does
nothing. A private package needs `privatePackages: { version: true, tag: true }`
in the config, and the App needs to push to the default branch.

### App credentials

Both workflows mint a GitHub App token: `check.yml` to push Renovate's
post-upgrade changes, `packages.yml` for the release commit and its tags. Pass
the App's client ID and private key as the `APP_CLIENT_ID` and `APP_PRIVATE_KEY`
secrets, which `secrets: inherit` covers.

A repository that stores no App credentials can have the workflow read them
instead, keeping nothing secret in GitHub. Grant the calling job
`id-token: write` and set four Actions variables:

| Variable                     | Description                                                                           |
| ---------------------------- | ------------------------------------------------------------------------------------- |
| `APP_CLIENT_ID`              | The App's client ID, which is not a secret                                            |
| `APP_PRIVATE_KEY_SECRET`     | Secret Manager secret holding the private key, as `projects/<project>/secrets/<name>` |
| `GOOGLE_PROJECT`             | Google Cloud project to authenticate against                                          |
| `WORKLOAD_IDENTITY_PROVIDER` | Full resource name of the Workload Identity provider that trusts the job's token      |

The job then authenticates with its own OIDC token through Workload Identity
Federation, reads the private key, mints the token, and deletes the Google
credentials before checking anything out. It takes this path only when the
secrets are absent, and a repository with neither fails on the first step,
naming what is missing.

## Actions

| Action                                                                      | Description                              |
| --------------------------------------------------------------------------- | ---------------------------------------- |
| [`actions/pnpm`](actions/pnpm/)                                             | Set up pnpm with caching                 |
| [`actions/github-action-bot-git-user`](actions/github-action-bot-git-user/) | Configure git user as GitHub Actions bot |
| [`actions/google-cloud-platform`](actions/google-cloud-platform/)           | Authenticate to Google Cloud             |
| [`actions/terraform`](actions/terraform/)                                   | Set up Terraform                         |
| [`actions/dagger-version`](actions/dagger-version/)                         | Resolve the Dagger engine version        |
| [`actions/generate`](actions/generate/)                                     | Run Dagger generators and recheck them   |
| [`actions/merge-base`](actions/merge-base/)                                 | Find a merge base and the changed paths  |
| [`actions/posthog-trace-status`](actions/posthog-trace-status/)             | Link a commit to its PostHog trace       |
| [`actions/github-release`](actions/github-release/)                         | Create GitHub releases for tags          |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for commit conventions, changelogs, the
release process and CI setup.

## License

MIT © [Filip Dupanović](https://github.com/langri-sha)

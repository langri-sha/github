# @langri-sha/github

## 0.40.2

### Patch Changes

- e828405: Remove .merge-base before staging uncommitted changes
- be98164: Allow consecutive merge-base lookups when Git ignores the generated `.merge-base` directory.

## 0.40.1

### Patch Changes

- bdba5da: Fix the post-upgrade job in `check.yml` for Beachball repositories that ignore `.merge-base`
- 9f01a71: Fix the post-upgrade job in `check.yml` when an update moves a Dagger module's version
- fa472f9: Accept a second run in `actions/generate` that only changes the workspace's `dagger.lock`

## 0.40.0

### Minor Changes

- 17fec63: Fail the post-upgrade job in `check.yml` when a changed package still lacks a Beachball change file

### Patch Changes

- 730eb77: Write the Beachball change files of `check.yml`'s post-upgrade job on Dagger 1.0.0, too
- 5bb6f72: Scope `check.yml`'s Dagger checks again on Dagger 1.0.0, which `dagger-scope` now needs. An older engine runs the full suite

## 0.39.0

### Minor Changes

- 5512e19: Fail the post-upgrade job in `check.yml` when its generators, or projen without Dagger, change or fail on their own output, and synthesize projen only with `projen/synth`
- 348657d: Add `actions/generate`, which runs Dagger generators and fails when a second run fails or changes their output

## 0.38.2

### Patch Changes

- 878bc92: Find projen generators in both Dagger link formats, so check.yml works for workspaces on Dagger beta.28 and beta.30.

## 0.38.1

### Patch Changes

- 4d7203a: Lint the reusable workflows clean.

## 0.38.0

### Minor Changes

- 8a8581b: Let reusable Check workflow callers scope pull request Dagger checks with
  rules in `dagger.toml`.

## 0.37.1

### Patch Changes

- 264e6ee: Run the dagger-version action with `python3`, so it works on runners without a `python` executable.

## 0.37.0

### Minor Changes

- da22abd: Add a generators input to the Check workflow.

## 0.36.0

### Minor Changes

- 67ff8cd: Add a build-packages input to the Packages workflow.

## 0.35.0

### Minor Changes

- 562cc88: Add a runs-on input to the Packages workflow.

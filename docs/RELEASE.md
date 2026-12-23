# ShowMyRig Release Procedure

## Current baseline

The repository is a local-first pnpm workspace. The release version is kept consistent in the root package and all four workspace packages.

## Before a release

1. Run `corepack pnpm install --frozen-lockfile`.
2. Run `corepack pnpm verify`.
3. Run `corepack pnpm release:check`.
4. Review the generated Web build and synthetic examples locally.
5. Review the diff for secrets, private paths, external telemetry and generated files.
6. Update `CHANGELOG.md` and the package version together.

## Tagging

After explicit maintainer approval, create an annotated tag matching the package version, for example `v0.6.0`, and push the branch and tag through the normal repository workflow. This procedure does not publish private rigs or generated reports.

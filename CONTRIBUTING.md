# Contributing to ShowMyRig

ShowMyRig is for AI operators and enthusiasts who want to understand and selectively share their agent architectures.

## Start here

- Try the synthetic demo in the README.
- Use only fictional or explicitly sanitized fixtures in tests, issues and pull requests.
- Keep collectors read-only, scoped, deterministic and component-specific.
- Preserve evidence distinctions and do not infer a relationship from a matching name.
- Add a test for parsing, missing data and privacy behavior.
- Treat selective sharing as a separate projection, not a CSS filter.

## Local checks

```bash
corepack pnpm install --frozen-lockfile
corepack pnpm verify
corepack pnpm release:check
```

When changing the UI, test the production Vite build in an actual browser when available. Use synthetic data only.

For a new collector, explain the exact read-only API calls, permissions, retained fields, evidence type and coverage limits. Never add credential discovery, unsolicited network scanning or access to Secret resources.

## Security reports

Do not publish secret values, personal data or a real system topology in an issue. Follow [SECURITY.md](SECURITY.md).

The project is at an early stage; a formal open-source license is not yet selected. Do not assume blanket redistribution rights until one is added.

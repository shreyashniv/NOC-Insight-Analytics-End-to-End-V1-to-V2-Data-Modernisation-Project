# Security policy

## Supported versions

Security fixes apply to the latest maintained release on the default branch. Demonstration tags are immutable; fixes create a new tag and release note.

## Reporting a vulnerability

Do not open a public issue for a suspected credential, exploitable dependency, unsafe query, data leak, or privacy concern. Use GitHub's private vulnerability reporting feature when enabled, or contact the repository owner through a private channel listed on the GitHub profile. Include affected commit, reproduction steps, impact, and the smallest safe evidence set. Never include live secrets or private data.

The maintainer should acknowledge a report within five business days, provide an initial severity assessment within ten business days, and coordinate disclosure after a fix or documented mitigation.

## Repository safeguards

- No secrets, personal paths, `.env` files, tokens, passwords, or private connection strings are committed.
- Examples use non-working placeholders and `.env.example`-style names only.
- SQL uses parameterised inputs where values are user-controlled.
- Data is synthetic or explicitly approved and minimised.
- CI performs secret, dependency, static, test, mapping, and repository-integrity checks without failure masking.
- Dependency versions are resolved; automated updates still require tests and human review.
- Generated artefacts do not contain raw sensitive rows by default.
- Branch protection requires review for data contracts, DQ rules, parity policy, KPI logic, SQL, and workflow changes.

## Threat model summary

Primary risks are accidental credential exposure, malicious CSV/formula content, unsafe database configuration, dependency compromise, SQL injection, path traversal, misleading evidence, and sensitive data leaking through logs or BI exports. Mitigations are documented in `docs/governance/risk-and-issues-register.md` and operational runbooks.

## Secret incident response

1. Revoke or rotate the credential immediately.
2. Preserve minimal private evidence.
3. Remove the secret from the current tree and assess history remediation.
4. Identify access and downstream impact.
5. add a decision/incident record without reproducing the secret.
6. add a prevention test or control.
7. notify affected parties through approved private channels.

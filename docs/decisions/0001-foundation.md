# ADR-0001: Use a modular upstream-based foundation

- Status: Proposed
- Date: 2026-12-15

## Context

Building a high-difficulty Android + Windows reverse-engineering lab from scratch would duplicate existing challenge apps, emulation/grading infrastructure, and Native protection examples. Upstream projects differ significantly in maturity, license, and build reproducibility.

## Decision

- Use MASDojo as the primary lab-platform candidate after audit.
- Use OWASP MAS Crackmes as independently versioned Android black-box targets.
- Build an ArmorLab-owned LicenseLab for device enrollment, server-side seat limits, signed offline grants, renewal and revocation.
- Treat N4TIVE and My-Simple-Crackme as optional external learning references, not core dependencies.
- Keep Windows execution in a separate runner adapter.

## Consequences

- Faster initial delivery and less duplicated infrastructure.
- Upstream updates and licenses remain traceable.
- MASDojo's newness and Windows gap must be addressed before declaring the platform production-ready.
- OWASP L3/L4 legacy build requirements must be pinned and documented.

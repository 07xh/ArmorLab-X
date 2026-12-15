# ArmorLab X

**AI-assisted Android + Windows reverse-engineering and authorization-security lab.**

ArmorLab X is a reproducible, self-hosted training environment for studying how complex software authorization is implemented, how protections behave at runtime, and how to design stronger authorization systems of our own.

> Status: **Architecture and upstream-audit phase**. No upstream source has been copied into this repository yet. The original project files are intended to use Apache-2.0; upstream dependencies retain their own licenses.

## Goals

- Use AI for bulk source review, symbol/string triage, call-graph reconstruction, crypto/API classification, trace comparison, test generation, and evidence reports.
- Keep human work focused on operating tools, running controlled experiments, and validating conclusions.
- Provide deliberately vulnerable and deliberately hardened targets that we own or are explicitly licensed to modify.
- Cover Android (Kotlin/Java + JNI/ELF/ARM64) and Windows (.NET + PE/x64/Native).
- Exercise online activation, device enrollment, seat limits, signed offline licenses, renewal, revocation, integrity checks, and protocol design.
- Preserve upstream projects as separately attributed dependencies or references; do not silently merge their code or licenses.

## Non-goals

- No testing against third-party production authorization services.
- No real accounts, real license keys, or real customer data in labs.
- No uncontrolled traffic generation or testing of public challenge backends.
- No claim that client-side reverse engineering can override server-side authorization decisions.

## Proposed foundation

| Role | Project | Decision |
|---|---|---|
| Lab platform / task grading | [MASDojo](https://github.com/rayhanhanaputra/MASDojo) | Primary platform candidate; Apache-2.0; audit before adopting |
| Android reverse-engineering targets | [OWASP MAS Crackmes](https://github.com/OWASP/mas-crackmes) | Primary challenge source; retain LGPL-3.0 boundary |
| Advanced Native practice | [N4TIVE](https://github.com/0xCD4/N4TIVE) | External learning reference only; CC BY-NC 4.0 |
| Windows Native practice | [My-Simple-Crackme](https://github.com/hovewoof/My-Simple-Crackme) | Optional MIT-licensed reference; verify build before adoption |

The first custom target will be **LicenseLab**: a local-only Android + Windows client pair backed by a mock license server. It will have deterministic fixtures, test accounts, test device identities, and a resettable database.

## Repository layout

```text
ArmorLab-X/
├── apps/
│   ├── android/license-lab/    # Android target (planned)
│   └── windows/license-lab/    # Windows target (planned)
├── server/license-lab/         # Local mock licensing service (planned)
├── runner/
│   ├── android/                 # Android emulator/device test adapter (planned)
│   └── windows/                 # Windows process/test adapter (planned)
├── curriculum/                  # Challenge specifications and acceptance criteria
├── evidence/templates/          # Evidence and analysis report templates
├── scripts/                     # Reproducible setup and analysis helpers
├── third_party/                 # Upstream inventory; no vendored code yet
└── docs/                        # Architecture, decisions, audit, and roadmap
```

## Learning workflow

1. **Recon:** AI inventories files, manifests, PE/ELF/DEX metadata, dependencies, and symbols.
2. **Static analysis:** AI ranks candidate authorization functions and reconstructs call/data flows.
3. **Dynamic observation:** the learner runs the approved lab target; AI prepares collection scripts and interprets outputs.
4. **Hypothesis:** record what is known, inferred, and unknown separately.
5. **Validation:** run a reproducible test against the local target/server.
6. **Evidence:** store hashes, tool versions, commands, logs, and conclusions.

## Current next steps

1. [x] Create the public GitHub repository `07xh/ArmorLab-X`.
2. [x] Initialize the repository with this scaffold.
3. [ ] Add pinned upstream references and artifact checksums without copying unreviewed source.
4. [ ] Run reproducible build and security-boundary audits for MASDojo and OWASP L3/L4.
5. [ ] Implement the first local-only LicenseLab specification and deterministic tests.

See [the upstream audit](docs/UPSTREAMS.md), [architecture](docs/ARCHITECTURE.md), and [roadmap](docs/ROADMAP.md).

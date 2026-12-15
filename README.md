# ArmorLab X

AI-assisted reverse-engineering lab for Android and Windows. The project focuses on understanding and testing software protection mechanisms through intentionally vulnerable, locally controlled training targets, then applying the lessons to an independently designed hybrid licensing system.

> Educational and defensive research only. Use only software and devices you own or are explicitly authorized to test.

## Project status

The repository is being initialized. See `docs/AUDIT-2026-12-15.md`, `docs/ARCHITECTURE.md`, `docs/UPSTREAMS.md`, and `docs/ROADMAP.md` for the initial audit and engineering plan.

## Scope

- Android: Java/Kotlin, JNI, native libraries, APK analysis, static and dynamic instrumentation.
- Windows: PE structure, native code, debugging, symbols, and controlled protection experiments.
- Licensing: hybrid online activation plus offline public-key verification, device-bound entitlements, bounded offline renewal, and server-side private-key protection.
- Evidence: reproducible test cases, source/version attribution, build records, and findings.

## Safety boundaries

- Practice targets are deliberately vulnerable and must run locally or in isolated test environments.
- No testing against third-party production systems without explicit authorization.
- No collection or reuse of real user credentials, tokens, or personal data.
- Third-party projects retain their own licenses and notices; no upstream source is copied into this repository without a separate license review.

## License

Original project material is licensed under Apache-2.0 unless a file states otherwise. Third-party components retain their respective licenses; see `THIRD_PARTY_NOTICES.md`.

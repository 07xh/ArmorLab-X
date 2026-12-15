# Build and validation plan

## Initial workstation profile

Target environment: Windows 11 + WSL2, Android SDK/NDK, JDK 17, Python 3.11+, Docker Desktop, Git, JADX, Ghidra, Frida tools, and an Android emulator or dedicated lab device.

MASDojo's upstream preflight recommends 16 GB RAM and about 40 GB free disk; the emulator + Docker workload is tight on 8 GB. The Windows path is documented through WSL2. Start with static/dry-run tasks before provisioning a rooted emulator.

## Gate A — MASDojo baseline

1. Pin the exact commit in `docs/UPSTREAMS.md`.
2. Run its documented `make doctor`.
3. Run backend and runner test suites.
4. Run `make solo` and verify the local UI and dry-run curriculum.
5. Only then provision an AVD and verify Frida-backed tasks.
6. Review Docker Compose port exposure, volumes, privilege, secrets, network access, grader sandboxing, and proof verification. Initial read found PostgreSQL/Redis ports published without explicit loopback binding and a Docker socket mounted into the backend; do not expose the stack to a LAN or public host before these are addressed.

## Gate B — OWASP L3/L4 baseline

- L3: old AGP 3.4.1 / Gradle 5.1.1 / compileSdk 28; test in a pinned legacy build container before attempting modernization.
- L4 v0.9: old Gradle/Android tooling; CMake expects an external OLLVM compiler tree. First validate the official prebuilt APK and record its hash. Rebuild only after the toolchain is documented.
- L4 v1.0: black-box challenge APK only; do not claim source reproducibility.

## Gate C — ArmorLab LicenseLab

- Local-only mock server; bind to loopback by default.
- Test signing keys only; never reuse production secrets.
- Deterministic test fixtures and seeded databases.
- Seat-limit concurrency tests must assert the invariant `active_devices <= seat_limit`.
- Offline license tests must verify signature, audience, device-key binding, validity window, and lease version.
- Build outputs are not considered verified until install/run tests pass on the intended platform.

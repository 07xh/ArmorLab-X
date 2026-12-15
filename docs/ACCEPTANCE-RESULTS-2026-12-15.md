# MASDojo acceptance results — 2026-12-15

This addendum records the remote CI evidence collected after the static source audit. All checks are against upstream commit `8689d73caa34aba29f9cf3cfd938ac2075abfea7`.

## Confirmed passing

| Check | Result | Evidence |
|---|---:|---|
| Backend tests | 94 passed, 2 warnings | [GitHub job logs](https://github.com/07xh/ArmorLab-X/actions/runs/49521385609) |
| Runner tests in dry-run mode | 95 passed | [GitHub job logs](https://github.com/07xh/ArmorLab-X/actions/runs/49521385609) |
| Frontend dependency install + production build | Passed | [GitHub Actions](https://github.com/07xh/ArmorLab-X/actions/runs/49521385609) |
| Docker Compose configuration | Passed | [GitHub Actions](https://github.com/07xh/ArmorLab-X/actions/runs/49521385609) |
| Backend, frontend, vulnerable API, dry-run runner, lab workstation images | Built successfully in the earlier build attempt | [GitHub Actions](https://github.com/07xh/ArmorLab-X/actions/runs/49520645723) |
| VaultBank / Pulse Android training APK build | Passed | [GitHub Actions](https://github.com/07xh/ArmorLab-X/actions/runs/49520645723) |

### Backend test fixture caveat

The unmodified upstream backend suite produced **91 passed / 3 failed**. All three failures were in `backend/tests/test_lab_workspace.py`: the test fixture monkeypatches `lab_bridge.all_flows` with a zero-argument lambda, while the current implementation calls `all_flows(serial)`.

ArmorLab-X records a one-line, test-only compatibility patch in `ci/patches/masdojo-backend-test-fixture.patch`. The upstream production code is unchanged. With this test fixture adapter, the suite completed with **94 passed**.

## Full Android/KVM runner image

The unmodified `runner/Dockerfile` failed on the current `python:3.11-slim` base because that floating tag resolved to Debian Trixie, where the requested `openjdk-17-jdk-headless` package is unavailable.

A CI-only compatibility patch is recorded in `ci/patches/masdojo-runner-bookworm-base.patch`, changing the base to `python:3.11-slim-bookworm`. The latest acceptance run is rebuilding the full Android runner image with that patch. This does **not** change upstream and is not a claim that the unmodified Dockerfile builds.

## Not yet verified

- Full Android/KVM runner image build with the Bookworm compatibility patch: pending in [the latest run](https://github.com/07xh/ArmorLab-X/actions).
- Actual emulator boot with `/dev/kvm`: not verified.
- Live Frida injection, RASP grading and `patch_assert` task 14 on a real emulator: not verified.
- End-to-end hosted multi-user deployment: not verified.
- Local build on the user's Windows/WSL2 machine: not performed from this execution environment.

**Acceptance interpretation:** static tests, frontend build, Compose validation and the APK build have passed. This is a useful baseline, not full runtime acceptance. The hosted security blockers in the source audit remain open regardless of build success.

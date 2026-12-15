# ArmorLab X architecture (proposal)

## System boundary

ArmorLab X is a local-first lab. All targets, accounts, license keys, device records, and server state are synthetic and resettable. No target is configured to contact a vendor's production service.

```text
                  +-----------------------------+
                  | AI analysis / evidence layer |
                  | inventory, xrefs, traces,    |
                  | crypto classification,      |
                  | reports and test generation |
                  +--------------+--------------+
                                 |
             +-------------------+-------------------+
             |                                       |
    +--------v---------+                    +--------v---------+
    | Android target   |                    | Windows target   |
    | Kotlin / JNI     |                    | .NET / PE / C++  |
    +--------+---------+                    +--------+---------+
             |                                       |
             +-------------------+-------------------+
                                 |
                     +-----------v-----------+
                     | Local mock license    |
                     | service + test DB     |
                     +-----------+-----------+
                                 |
                     +-----------v-----------+
                     | Test runner / grader  |
                     | Android + Windows     |
                     +-----------------------+
```

## Platform strategy

- Start from MASDojo's self-hosted challenge/grading model only after a reproducible build and security review.
- Keep OWASP Crackmes as independent black-box challenge targets; preserve upstream provenance and license boundaries.
- Add an ArmorLab-owned LicenseLab app pair and mock server rather than modifying OWASP apps to pretend they are license products.
- Add a Windows runner adapter separately; do not force Android emulator assumptions into Windows execution.

## LicenseLab authorization model

1. Device enrollment creates a per-install device key pair.
2. The server stores the device public key and account/device relationship.
3. The server enforces seat count transactionally and is the source of truth.
4. The server signs a short-lived license grant; clients verify using a pinned public key.
5. Offline mode uses a bounded lease with explicit expiry and last-renewal metadata.
6. Revocation takes effect online immediately and offline at the next lease boundary.
7. Device fingerprints are diagnostic/risk signals, not the sole proof of device identity.
8. Test fixtures provide deterministic keys, timestamps, device IDs, and expected results.

## Security test matrix

- Enrollment: new device, duplicate enrollment, key rotation, reinstall, device loss.
- Seat control: at limit, over limit, concurrent enrollments, unbind/rebind, stale records.
- License: valid, altered payload, invalid signature, wrong audience, wrong device key, expiry, not-yet-valid, revoked, unsupported version.
- Offline: no network, clock skew, lease expiry, renewal failure, rollback attempt.
- Integrity: modified DEX/SO/EXE, signature mismatch, corrupted resources, debug build.
- Protocol: nonce reuse, replay, timestamp boundary, malformed payload, server error, rate limit.

## Evidence contract

Every finding must be tagged as one of:

- `OBSERVED`: directly seen in source, runtime logs, or a reproducible test.
- `INFERRED`: likely explanation supported by evidence but not yet tested.
- `UNKNOWN`: unavailable without server source, additional instrumentation, or a controlled experiment.

Every report records artifact SHA-256, upstream commit, tool versions, commands, environment, expected result, actual result, and limitations.

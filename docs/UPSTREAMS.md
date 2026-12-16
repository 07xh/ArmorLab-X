# Upstream audit and dependency decisions

Audit date: 2026-12-15. References are pinned to the inspected default-branch commits below; re-check before importing because upstreams can change.

## Candidate matrix

| Project | Inspected ref | License | Evidence / strengths | Limitations | Decision |
|---|---|---|---|---|---|
| OWASP/mas-crackmes | `d27a4857b79289cdd88fda423f519f8cd4c42db1` (`master`) | LGPL-3.0 | Established OWASP Android crackmes; L1-L4; L3 contains Java + a large JNI/C++ native library; L4 v0.9 source includes white-box AES and native code | L3 uses old AGP 3.4.1 / Gradle 5.1.1 / compileSdk 28. L4 uses old AGP/Gradle and its CMake config references an external OLLVM compiler tree not present in this repository. L4 v1.0 has no source | Use original APKs as black-box targets; keep source in a separate LGPL boundary. Do not make L4 the initial build base |
| rayhanhanaputra/MASDojo | `8689d73caa34aba29f9cf3cfd938ac2075abfea7` (`main`) | Apache-2.0 | 30 curriculum tasks, 12-module pathway described upstream, 763 tracked tree entries, 31 task directories including template, backend/runner tests, local solo mode, emulator-backed grading, evidence/proof output, optional AI mentor | Recent project; no independent build/test run performed here; Windows host setup is via WSL2 and 16 GB RAM / ~40 GB disk recommended. Compose currently publishes PostgreSQL and Redis ports without explicit loopback binding and mounts the Docker socket into the backend; treat it as a local lab, not a hardened public multi-tenant service, until these boundaries are reviewed | Primary platform candidate. Audit build, container isolation, grader trust boundaries, and task coverage before adopting or forking |
| 0xCD4/N4TIVE | `110c1f2c2210d3025d1a85c2f238a18a5f433dc8` (`main`) | CC BY-NC 4.0 | Eight Native Android challenges; custom VM, JNI registration, anti-debug checks, ELF note, signal-handler flow; active through 2026-11 | Non-commercial license; includes memory-corruption exploitation challenges that are outside this project's authorization focus | Link as an optional personal-study reference only; do not vendor or relicense its code |
| hovewoof/My-Simple-Crackme | `1769e7b62e80957009ea13497e1842eda9f106b0` (`master`) | MIT | Windows x64 C++ sample with string obfuscation, integrity checks, anti-debug/anti-disassembly, VM checks, self-modifying code | Last source push 2023-10; build notes target Visual Studio Build Tools v143 / Windows 11; small single-purpose sample, not an authorization system | Optional Windows Native reference; audit and modernize only if useful |
| fiadpratama/CTF-application | `59a6f46d8dddacba698b18ef2a21635c9421b1c8` (`main`) | MIT | Android JNI crypto, AES-GCM protocol flow, Node.js backend, recent commits | Very small community footprint; source contains fallback key/token constants and simple obfuscation examples; its public backend is not our test target | Reference only for protocol-flow exercises; do not reuse its crypto or authorization design as a security baseline |
| OWASP/MASTG-Hacking-Playground | `db219a1011e6735cf0c6c08ba929a27ef40e1873` (`master`) | GPL-3.0 | Educational Android/iOS apps and backend examples | Older stack and GPL obligations; broad mobile security rather than focused authorization reverse engineering | Do not vendor in the initial version |

## Important OWASP details

- MAS Crackmes repository identifies itself as the source for the UnCrackable Apps and warns that reading source spoils the black-box challenge.
- OWASP describes L4 v0.9 as the source-available, softened release; L4 v1.0 is a harder CTF release without public source.
- L3's checked-in build configuration is old. Its native source is substantial (about 149 KB in `foo.cpp`).
- L4's CMake file points at `ollvm-tll/build/...`; that toolchain is not present in the checked repository tree. Treat source rebuild as a separate toolchain-reconstruction task.

## License handling policy

- Original ArmorLab X code: Apache-2.0 (full license text is included in `LICENSE`).
- MASDojo: if adopted, preserve Apache-2.0 license and NOTICE/attribution material.
- OWASP MAS Crackmes: keep as a separate dependency/submodule or separate download; retain LGPL-3.0 notices and comply with source/relinking obligations for any distributed modified/combined work.
- N4TIVE: do not vendor; CC BY-NC 4.0 is not compatible with a general commercial-reuse promise.
- Windows Crackme and CTF-application: preserve MIT license notices if any code is copied.
- Never assume a repository's license covers third-party assets inside it; inspect notices and per-file licenses.

## Audit confidence

This is a repository-structure, metadata, README, build-file, and selected-source audit. It is **not** a full source-code security audit, successful build, or runtime verification. Those are explicit follow-up gates.

## Network and system security candidates (2026-12-16)

The following refs were inspected through upstream GitHub metadata, source files, Docker Compose files and license documents. This is a focused source/configuration review, not a full penetration test or successful runtime verification.

| Project | Inspected ref | License | Decision |
|---|---|---|---|
| OWASP Juice Shop | tag v20.5.0, commit ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23 | MIT | First Web target candidate; staged local-only Compose profile; image digest and Windows runtime acceptance pending |
| Knossos | commit d5c8294560bdf14c56dd1c3706ab014e970aedbf | MIT | Do not run upstream Compose unchanged; candidate pending a reduced, hardened profile |
| StratoCyberLab | commit 247c707dbc15bda53af9992fbd11f173eb395ebd | GPL-2.0 | UX/curriculum reference only; do not vendor into Apache-2.0 core |
| Labtainers | commit 51d9f30fb59b2145a8e3400bfed78b74338ec034 | Public-domain framework; per-lab/third-party licenses vary | Curriculum and lab-design reference; review each lab separately |
| GOAD | commit 74af01eb9916e524557b3e73f390cb670f403ea1 | GPL-3.0 | Deferred to a dedicated host due to GOAD-Light resource requirements |

### Knossos source/configuration findings

1. docker-compose.yml uses variable-default host port mappings such as WEB_PORT=8081, JUICE_PORT=3000, GOPHISH_ADMIN_PORT=3333 and VNC_PORT=5901 without an explicit host IP. .env.example supplies bare port numbers, so Docker's default host binding is not loopback-only. This conflicts with the broad statement in SECURITY.md that the Compose file binds only to localhost. The scoreboard port is explicitly bound to 127.0.0.1, but that does not make the other mappings loopback-only.
2. The scoreboard service mounts /var/run/docker.sock; its own source uses the Docker SDK for restart, reset, flag replanting and container management. Access to this control page therefore implies highly privileged host Docker control. Do not reuse this panel inside ArmorLab-X.
3. The reviewed scoreboard/app.py uses the fixed fallback Flask secret pentesttv-lab-local. The reviewed route set showed no user authentication or CSRF protection. This observation is limited to the inspected source paths and is not a claim about every possible deployment wrapper.
4. scripts/pin-digests.ps1 pins several image variables but omits MYSQL_IMAGE and POSTGRES_IMAGE, while both are consumed by the Compose file. The resulting deployment is not fully digest-pinned by that script.
5. The full range includes phishing, payload delivery, persistence and C2 components. These are not part of ArmorLab-X's first network-learning phase.

Decision: keep Knossos as a candidate/reference. If adopted, create a reduced ArmorLab-owned Compose profile, bind every published port to 127.0.0.1, remove the upstream Docker-Socket scoreboard, pin every image, and exclude the higher-risk modules from the initial course.

### StratoCyberLab source/configuration findings

- The top-level Dashboard service mounts the host Docker Socket.
- Its plugin documentation explicitly warns that third-party plugins may mount the Docker Socket and obtain root-equivalent host control.
- The project is GPL-2.0, so its source remains outside the Apache-2.0 ArmorLab-X core.

Decision: reuse only architectural ideas such as challenge navigation, WebSSH and hint presentation; do not embed its Dashboard or plugin runtime.

### Juice Shop first-target profile

- The v20.5.0 tag resolves to commit ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23.
- The upstream Dockerfile uses a distroless Node 24 runtime and non-root UID 65532.
- ArmorLab-X stages its own Compose profile with loopback-only host binding, an internal Docker network, dropped capabilities, no-new-privileges and resource limits.
- The OCI image digest has not yet been recorded and no Windows host runtime test has been performed.

Decision: remain candidate. The Runner intentionally blocks startup until digest pinning and runtime acceptance are complete.

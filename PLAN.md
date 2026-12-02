# mobileDOPE — Backlog plan

As of 2026-11-28. Tier 6. Tracker: GitHub karlgroves/mobileDOPE (checkout `mobileDOPE/app`).
Sources read: 16 open issues, 0 open PRs, memory `backlog/github/karlgroves__mobileDOPE.md`,
no Jira, local `origin/main`@4bc38ec (2026-11-09, v1.2.0) and `origin/develop`@9381c49
(2026-11-13), package.json scripts, `develop` lockfile, `gh pr view 250` (read-only).
Not checked: `npm run check:all` today; Simulator or emulator runs; the fixed picomatch 2.x
version. Local refs are stale: PR #250 merged 2026-11-16 but is not in local `origin/develop`.

Refreshed 2026-12-02 against the tracker: 16 open issues (#251 closed, #253 new), 1 open PR
(this one), `origin/main`@4bc38ec, `origin/develop`@4f24562. See the Change log.

## Goal

Ship a v1.2.1 release of what `develop` holds beyond v1.2.0. Finish the follow-ups of the
accepted ADRs (#66, #67) and the started features (#63, #220). Close verification-only issues with
Simulator or emulator evidence. Hardware, store and account work stays parked.

## Definition of Done

- [ ] #192 closed with a Simulator cold-launch check recorded in the issue.
- [ ] #215 closed with an Android emulator check of the chosen export folder, after Karl
      revises its first criterion to manual exports only (Decision 5).
- [ ] #67 closed: app lock gate on launch and foreground, Settings switch, grace period (ADR-015).
      The same PR updates `PRIVACY.md` and the CLAUDE.md "Data Privacy" section. measured:
      CLAUDE.md says the lock is "accepted but not yet shipped" and keeps a bullet excusing
      its permissions until the gate ships; that PR rewrites the first and deletes the second.
- [ ] #66 closed: in-app QR display, `mobiledope://` import route, encrypted backup (ADR-016).
- [ ] #220 closed: Environment-screen gust input + migration, wind-table bracket, gust in
      log/export/import.
- [ ] #63 closed: template DB, custom target upload, targets in data export, marking from the
      entry screen.
- [ ] #217 and #222 closed against the reference data Karl picks (Decision 1), or deferred
      by his answer.
- [ ] #111 closed by Karl's answer on the local-only crash log ADR (PR #210).
- [ ] `npm run check:all` (or the repo's full gate) exits 0 on `develop` with Node per `.nvmrc`.
- [ ] A release PR `release/x.y.z` -> `main` exists with a `/pr-review` verdict; Karl approves
      and merges; Karl pushes tag `vx.y.z` (a `v*` tag push starts `eas-build.yml`).
- [ ] Every merged PR has a `/pr-review` verdict recorded at its head SHA.

Nothing outside this list is required for Done.

## Current state

- measured: v1.2.0 merged to `main` 2026-11-09 (release PR #243) and deliberately not tagged:
  no `v1.2.0` tag or GitHub release exists, because a `v*` tag push starts an EAS build.
- measured: `develop` carries what `main` lacks: #244, #246, the UTC timestamp fix (commit
  9381c49; `#233` does not resolve on GitHub), #250, and the security fixes #254, #255, #257
  and #259.
- measured: #251 closed as not planned 2026-11-30; its advisory, GHSA-fc5q-39xc-vjpf, was
  withdrawn upstream.
- measured (memory): ADR-015 (app lock) and ADR-016 (QR + encrypted backup) accepted
  2026-11-06. PRs #218 and #219 delivered only the first slice of each.
- measured (memory): #220 slice 1 (calculator bracket, PR #226) and #63 slice 1 (PNG share,
  PR #214) merged. Follow-ups listed in memory Open Items.
- measured (memory): #192's code fix (PR #203) is on `main`; only the Simulator check remains.
- measured: #215's manual-export slice merged as PR #239 ("Part of"); automatic backups stay
  private by owner ruling; Android device behaviour unverified.
- measured (memory): #222 slice merged (PR #238, "Part of"); third-party comparison open.
- measured: one local unpushed branch remains, `fix-db-timestamps-utc` (2026-11-12; #228
  fixed by commit 9381c49). `feat/163-windage-offsets` is gone. hypothesis: superseded.
- measured: the main checkout is on `develop`, behind its upstream. Do not pull it from a
  session; work in a worktree.

## Finish first: existing work

- No other open PRs.
- The unpushed local branch: Decision 4. Do not delete it from a session.
- WIP rule: no more than 2 PRs open at once.

## Work items (in order)

### Milestone 1 — release

| Ref            | Done when                                                   | Verify                                        | Size | Depends on |
| -------------- | ----------------------------------------------------------- | --------------------------------------------- | ---- | ---------- |
| Release v1.2.1 | release PR approved and merged by Karl; Karl pushes the tag | `git tag --contains <merge>`; CHANGELOG entry | S    | Decision 3 |

### Milestone 2 — verification-only closes

| Ref                        | Done when                                      | Verify                                                                      | Size | Depends on |
| -------------------------- | ---------------------------------------------- | --------------------------------------------------------------------------- | ---- | ---------- |
| #192 cold-launch check     | session start keeps the measured snapshot time | iOS Simulator: start a session after a cold launch; screenshot in the issue | S    | none       |
| #215 Android export folder | export copies into the chosen SAF folder       | Android emulator run; screenshot in the issue                               | S    | Decision 5 |

### Milestone 3 — accepted ADR follow-ups

| Ref                                   | Done when                                                            | Verify                           | Size | Depends on |
| ------------------------------------- | -------------------------------------------------------------------- | -------------------------------- | ---- | ---------- |
| #67 lock gate + switch + grace period | lock shows on launch and on foreground after the grace period        | component tests; Simulator check | M    | none       |
| #66 in-app QR display                 | profile QR renders in-app                                            | component test                   | S    | none       |
| #66 deep-link import route            | `mobiledope://` opens an import confirm screen                       | unit + navigation test           | M    | QR display |
| #66 encrypted backup                  | export with passphrase; restore round-trips; passphrase never stored | unit tests with @noble vectors   | M    | none       |

### Milestone 4 — started features

| Ref                                         | Done when                                       | Verify                          | Size | Depends on  |
| ------------------------------------------- | ----------------------------------------------- | ------------------------------- | ---- | ----------- |
| #220 gust input + snapshot migration        | Environment screen saves lull and gust          | migration test; repository test | M    | none        |
| #220 wind-table bracket                     | table shows lull and gust holds                 | component test                  | S    | gust input  |
| #220 gust in log/export/import              | round-trip keeps both speeds                    | export/import tests             | S    | gust input  |
| #63 template DB + custom upload             | user picks a template or uploads an image       | repository + component tests    | M    | none        |
| #63 export inclusion + entry-screen marking | targets in full backup; marking from DOPE entry | export tests; component test    | M    | template DB |
| #217 + #222 solver benchmark                | benchmark suite passes within stated tolerance  | `npm test -- benchmark`         | M    | Decision 1  |

Each slice PR says "Part of #N". The last slice says "Closes #N".

## Close or defer (not in this plan)

- Defer #61 (store release pipeline): needs store accounts, signing and devices (owner,
  2026-11-06: leave as is).
- Defer #216 (manual device/UAT pass): all 14 boxes need hardware or people.
- Defer #221 (Kestrel/chronograph BLE): blocked on hardware and protocols (2026-11-08).
- Defer #223 (cloud sync): blocked on a sync architecture ADR (2026-11-08).
- Defer #224 (Wallet passes): blocked on Apple/Google signing accounts (2026-11-08).
- Defer #72 (Phase 3 umbrella): owner keeps it parked (2026-11-06).

## Decisions needed from Karl

1. Which reference data for #217/#222? Recommended: (A) JBM output for 3-5 fixed loads, run
   by you or a worker you permit. Blocks: the benchmark item.
2. Accept the local-only crash log ADR from PR #210 and close #111? Recommended: yes; it keeps
   the no-network commitment. Blocks: #111.
3. Cut v1.2.1 from `develop` now? Recommended: yes; it ships the UTC timestamp fix and the
   security fixes (#257, #259). Blocks: Milestone 1 release.
4. Delete the unpushed branch `fix-db-timestamps-utc`? Recommended: yes, after a glance; #228
   closed via commit 9381c49. Blocks: nothing.
5. Revise #215's first criterion ("exports and scheduled backups write there") to manual
   exports only? Recommended: yes; it matches the 2026-11-08 ruling that automatic backups
   stay private. Blocks: closing #215.

## Guardrails against drift

- New issues filed after 2026-11-28 do not enter this plan unless they block a Done line.
  They go to the tracker, not here.
- No refactors, upgrades or "while I'm here" changes beyond the listed items.
- Each PR maps to one listed item and says "Closes #N" or "Part of #N".
- Change this plan only by editing it with a dated Change log line stating why.
- Stop condition: when every Done line is checked, stop and report. Do not keep polishing.
- Offline-first, no network layer. No analytics or crash SDK (pending Decision 2).
- Follow ADR-015/016 exactly: no expo-camera for QR; never store the backup passphrase.
- Automatic backups stay private; the SAF folder is for manual exports only (2026-11-08).
- TDD: the test lands in the same PR, written first.
- `lint` ratchet is `--max-warnings=625`. Do not raise it.
- No EAS build or store submission from a session.

## Risks

1. measured: the pre-push audit waivers expire on 2026-12-29 (image-size, cleared by #253)
   and 2027-01-01 (tar). After that the pre-push gate blocks every push. Mitigation: land the
   plan's PRs before then, or renew or clear the waivers in their own PR.
2. measured: Simulator-only criteria were left unverified before (#228, #232). Mitigation:
   use the iOS Simulator tool and attach screenshots before closing.
3. hypothesis: the gust snapshot migration breaks old backups on import. Mitigation: an
   import test with a pre-migration backup fixture.
4. hypothesis: encrypted backup KDF is slow on old devices. Mitigation: a perf test in
   `npm run test:perf` with a fixed iteration count.

## Change log

- 2026-11-28: Created from the backlog (16 issues, 0 PRs, no Jira).
- 2026-12-02: Refreshed in review. #251 closed as not planned (advisory withdrawn), so
  Milestone 1 is the release alone. Added the v1.2.0 tag state, the develop security fixes,
  the CLAUDE.md wording, Decision 5 for #215 and the waiver-expiry risk. #253 (filed
  2026-11-30) stays out under the new-issue guardrail.

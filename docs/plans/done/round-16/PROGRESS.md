# Round 16 progress

```
Round 16  🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩  3/3

Plan 1    🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩  3/3
```

Plan 1: [automatic-update-check.md](automatic-update-check.md). Spec: [../../../specs/done/round-16/automatic-update-check.md](../../../specs/done/round-16/automatic-update-check.md).

### ✅ Task 1: Saved answer and daily rule (f3bc5c2)

- **You get:** the answer and last-check files, the 24-hour rule.
- **Checks:** unit tests in `update.rs`.
- [x] tests · [x] code · [x] commit

### ✅ Task 2: Launch check, first-launch dialog, status-bar notice (312d71d, 320475a)

- **You get:** the dialog on first launch, the daily check, the notice.
- **Checks:** harness tests; no dialog under `--screenshot`.
- [x] tests · [x] code · [x] commit

### ✅ Task 3: Help menu toggle and docs (9125bae)

- **You get:** **Check for updates at startup** in Help; manual updated.
- **Checks:** gate, real-app launch.
- [x] tests · [x] code · [x] docs · [x] commit
- **Owner check:** passed 2026-12-22 (dialog, files written, no second request; fix bb6759a)

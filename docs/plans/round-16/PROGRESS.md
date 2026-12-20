# Round 16 progress

```
Round 16  🟩🟩🟩🟩🟩🟩⬜⬜⬜⬜  2/3

Plan 1    🟩🟩🟩🟩🟩🟩⬜⬜⬜⬜  2/3
```

Plan 1: [automatic-update-check.md](automatic-update-check.md). Spec: [../../specs/round-16/automatic-update-check.md](../../specs/round-16/automatic-update-check.md).

### ✅ Task 1: Saved answer and daily rule (f3bc5c2)

- **You get:** the answer and last-check files, the 24-hour rule.
- **Checks:** unit tests in `update.rs`.
- [x] tests · [x] code · [x] commit

### ✅ Task 2: Launch check, first-launch dialog, status-bar notice (312d71d, 320475a)

- **You get:** the dialog on first launch, the daily check, the notice.
- **Checks:** harness tests; no dialog under `--screenshot`.
- [x] tests · [x] code · [x] commit

### ⬜ Task 3: Help menu toggle and docs

- **You get:** **Check for updates at startup** in Help; manual updated.
- **Checks:** gate, real-app launch.
- [ ] tests · [ ] code · [ ] docs · [ ] commit

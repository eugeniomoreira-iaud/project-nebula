# Automatic Update Check Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ask once on first launch whether Nebula may check GitHub for new versions, then check at most once a day and show a status-bar notice when one exists.

**Architecture:** All update logic stays in `crates/nebula-app/src/update.rs`: the saved answer and last-check time are two small files in `dev_log::data_dir()`, read through pure functions that take the folder as a parameter so tests never touch the real one. `app.rs` starts the automatic check at launch behind the existing `screenshot.is_none()` guard, shows the first-launch dialog, and draws the notice in the status bar. A new `Command::ToggleUpdateCheck` adds the Help menu item.

**Tech Stack:** Rust, egui/eframe 0.33, `curl` subprocess (existing `update::fetch`), `serde_json`.

**Spec:** [docs/specs/round-16/automatic-update-check.md](../../../specs/done/round-16/automatic-update-check.md)

## Global Constraints

- Nothing is sent before the user answers **Check automatically**.
- Files in `dev_log::data_dir()`: `update-check` holds one line `on` or `off`; `update-checked` holds Unix seconds of the last successful automatic check.
- Missing or damaged `update-check` means not asked; never check on a damaged file.
- Check when `update-checked` is missing, unreadable, more than 24 hours old, or in the future.
- A failed check writes nothing to `update-checked` and shows nothing; it goes to the dev log when Debug mode is on.
- No dialog and no request with `--screenshot` or in tests.
- Dialog copy, title **Check for updates automatically?**, buttons **Check automatically** and **Not now**, body exactly as in the spec.
- Notice text: `Nebula {tag} is available · Download`; Download opens the release page; the notice is closable.
- Help menu label: **Check for updates at startup** (checkable), placed right after **Check for updates…**.
- No new crate dependency.

## Review Focus

1. `update-check` with trailing newline or CRLF (`on\r\n`, edited in Notepad): reads as `on`. Test in Task 1.
2. Data folder unresolvable (no `LOCALAPPDATA`/`HOME`): no dialog, no check, no error. Test in Task 2.
3. Dialog closed with Esc or ×: nothing written, asked again next launch. Test in Task 2.
4. Turning the menu item on does not fire a request in the same session. Test in Task 3.
5. Cloud opened from command line while the dialog is up loads normally. Test in Task 2.

---

### Task 1: Saved answer and daily rule

**Files:**
- Modify: `crates/nebula-app/src/update.rs`

**Interfaces:**
- Produces:
  - `pub(crate) enum AutoCheck { On, Off }`
  - `pub(crate) fn load_answer(dir: &Path) -> Option<AutoCheck>` (None = not asked)
  - `pub(crate) fn save_answer(dir: &Path, answer: AutoCheck) -> io::Result<()>` (creates `dir`)
  - `pub(crate) fn due(dir: &Path, now: u64) -> bool`
  - `pub(crate) fn mark_checked(dir: &Path, now: u64) -> io::Result<()>`
  - `const DAY: u64 = 86_400;`

- [ ] **Step 1: Write the failing tests** in `update.rs` `mod tests`, each in a fresh temp folder (`tempfile` is not a dependency; use `std::env::temp_dir().join(format!("nebula-update-{}-{name}", std::process::id()))`, removed at the end):

```rust
#[test]
fn answer_round_trips_and_damage_means_not_asked() {
    // missing -> None; save On -> Some(On); save Off -> Some(Off)
    // "on\r\n" -> Some(On); "yes" -> None; "" -> None
}

#[test]
fn due_once_a_day() {
    // no file -> due(dir, 1000)
    // mark_checked(dir, 1000): due(dir, 1000 + DAY - 1) == false, due(dir, 1000 + DAY + 1) == true
    // due(dir, 999) == true  (clock set back)
    // file "garbage" -> due == true
}
```

- [ ] **Step 2: Run** `cargo test -p nebula-app update::` — expect FAIL (items not defined).
- [ ] **Step 3: Implement** the five items. File names `update-check` and `update-checked`; read with `fs::read_to_string` and `trim()`.
- [ ] **Step 4: Run** `cargo test -p nebula-app update::` — expect PASS.
- [ ] **Step 5: Commit** `feat: store the update-check answer and the daily rule`

### Task 2: Launch check, first-launch dialog, status-bar notice

**Files:**
- Modify: `crates/nebula-app/src/update.rs`, `crates/nebula-app/src/app.rs` (startup block near the `if app.screenshot.is_none()` at about line 852, and the frame where `update_check.show` runs), `crates/nebula-app/src/app/panels.rs` (`status_bar`)

**Interfaces:**
- Consumes: Task 1 items; existing `fetch`, `read`, `Answer`.
- Produces:
  - `UpdateCheck` fields `asking: bool` (dialog open) and `notice: Option<Answer>`.
  - `pub(crate) fn launch(&mut self, ctx: &egui::Context, dir: Option<&Path>, now: u64)`: `dir == None` does nothing; `load_answer == None` sets `asking`; `On` and `due` starts the automatic check.
  - `pub(crate) fn start_auto(&mut self, ctx: &egui::Context, dir: PathBuf, now: u64)`: same thread as `start`, but on success with a URL sets `notice` and calls `mark_checked`; success without URL only calls `mark_checked`; error sets nothing and is returned for the dev log.
  - `pub(crate) fn notice_ui(&mut self, ui: &mut egui::Ui)`: draws the notice with a close button; called from `status_bar`.
  - `Answer` gains `pub(crate) tag: Option<String>` so the notice can say `Nebula {tag} is available`.

- [ ] **Step 1: Write the failing tests** in `update.rs` (logic) and `app.rs` tests (harness):

```rust
#[test]
fn launch_asks_only_when_not_asked() {
    // dir with no answer -> asking == true, pending.is_none()
    // dir with Off -> asking == false, pending.is_none()
    // dir == None -> asking == false, pending.is_none()
}

#[test]
fn dialog_buttons_save_and_closing_saves_nothing() {
    // harness: asking = true; click "Not now" -> load_answer == Some(Off), asking == false
    // fresh dir; asking = true; press Esc -> load_answer == None, asking == false
}

#[test]
fn screenshot_runs_never_ask() {
    // app built with --screenshot options -> update_check.asking == false
}

#[test]
fn dialog_does_not_block_a_command_line_open() {
    // app built with --open <fixture> and no answer -> cloud is in scene, asking == true
}

#[test]
fn notice_shows_tag_and_link() {
    // update_check.notice = Some(read(reply("v9.0.0"), "0.6.6")); status bar text contains
    // "Nebula v9.0.0 is available" and a "Download" link; click close -> notice == None
}
```

- [ ] **Step 2: Run** `cargo test -p nebula-app` — expect FAIL.
- [ ] **Step 3: Implement.** In `app.rs`, inside `if app.screenshot.is_none()`, call `app.update_check.launch(ctx, crate::dev_log::data_dir().ok().as_deref(), now)` with `now` from `SystemTime::now()` since `UNIX_EPOCH`. The dialog is an `egui::Window` anchored centre, not added to `modal_open()`. **Check automatically** saves `On` and calls `start_auto`; **Not now** saves `Off`. Esc or × only clears `asking`. Errors from `start_auto` go through `log_event("update_check_failed", json!({"error": e}))`.
- [ ] **Step 4: Run** `cargo test -p nebula-app` — expect PASS.
- [ ] **Step 5: Commit** `feat: ask once and check for updates at launch`

### Task 3: Help menu toggle and docs

**Files:**
- Modify: `crates/nebula-app/src/commands.rs` (enum, `label`, Help `items` after `I(C::CheckUpdates)`, the ordering table near line 852), `crates/nebula-app/src/app/menu_model.rs` (checked state), `crates/nebula-app/src/app.rs` (`run_command`), `docs/site/src/install.md`, `docs/site/src/interface.md`

**Interfaces:**
- Consumes: `load_answer`, `save_answer`.
- Produces: `Command::ToggleUpdateCheck`, label `"Check for updates at startup"`, checked = `load_answer(dir) == Some(On)`.

- [ ] **Step 1: Write the failing tests:**

```rust
#[test]
fn help_menu_toggle_flips_the_answer_without_checking() {
    // answer Off; run ToggleUpdateCheck -> load_answer == Some(On), update_check.pending.is_none()
    // run again -> Some(Off)
    // menu model: checked_of(Help, ToggleUpdateCheck) == Some(Some(false)) after the second run
}
```

- [ ] **Step 2: Run** `cargo test -p nebula-app` — expect FAIL.
- [ ] **Step 3: Implement** the command; with no data folder it shows `"Could not save the setting"` in `edit_tool.message`. Document the prompt, the menu item, the daily rule and what is sent (one HTTPS request to the GitHub API; GitHub sees the IP address) in `install.md`, and add the item to the Help row of the menu table in `interface.md`.
- [ ] **Step 4: Run the gate:** `cargo fmt --all --check && cargo clippy --workspace --all-targets -- -D warnings && cargo test --workspace` — expect PASS.
- [ ] **Step 5: Real-app check:** with a fresh data folder, `cargo run -p nebula-app -- --screenshot .shots/update.png` shows no dialog; a normal launch shows it.
- [ ] **Step 6: Commit** `feat: toggle the automatic update check from the Help menu`

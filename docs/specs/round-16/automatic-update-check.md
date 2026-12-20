# Automatic update check: spec

Status: draft, 2026-12-20. Waits for the owner's answers to the open decisions
below. Nothing in this spec has been executed.

## Why

Nebula is installed from GitHub Releases and has no auto-updater. **Help >
Check for updates…** (`crates/nebula-app/src/update.rs`) asks GitHub for the
latest release, but only when the user clicks it, so most users run an old
version without knowing. Bug reports then arrive against fixed versions.

Asking at install time works only on Windows: the macOS `.dmg` is drag and
drop, with no installer step. Asking on the first launch of the app works the
same on both platforms.

## Goals

1. On first launch, ask once whether Nebula may check for new versions at
   startup. Nothing is sent before the user answers yes.
2. When the user said yes, check in the background at most once a day and say
   so only when a newer version exists.
3. Let the user change the answer at any time from the Help menu.

## Not in scope

- Downloading or installing updates. The notice links to the release page;
  the user downloads the installer as today.
- A checkbox in the Windows installer. It could pre-answer the prompt later.
- Release notes inside the app, beta channels, skipping a version.
- Telemetry of any kind. The check sends what the manual check sends today:
  one HTTPS GET to the GitHub API, with the User-Agent `nebula`.

## What the user sees

### First launch

After the window first shows, a small dialog:

> **Check for updates automatically?**
>
> Nebula can ask GitHub once a day whether a newer version is out. Only the
> request itself is sent, and GitHub sees your IP address. You can change this
> later in the Help menu.
>
> [Check automatically] [Not now]

- **Check automatically** saves `on` and runs the first check right away.
- **Not now** saves `off`.
- Closing the dialog (title-bar ×, Esc) saves nothing: the question comes back
  on the next launch.
- The dialog does not block the app. A cloud opened from the command line or a
  file association loads behind it.

### Help menu

Next to **Check for updates…**, a checkable item **Check for updates at
startup** shows and flips the saved answer. Turning it on does not check at
once; the next launch does. It is also in the command palette.

The manual **Check for updates…** is unchanged and works whatever the answer.

### When a newer version exists

A non-modal notice in the status bar: "Nebula v0.7.0 is available ·
Download". **Download** opens the release page in the browser, as the manual
check's link does. The notice has a close button and stays until closed or
until the app quits.

### When the check fails or there is nothing new

Nothing is shown. A failure (offline, proxy, GitHub rate limit, bad reply) is
written to the dev log when Debug mode is on, and the check is tried again on
the next launch, since a failed check does not count as the day's check.

## How it works

- **Saved answer:** the file `update-check` in the per-user data folder
  (`dev_log::data_dir()`, the same folder as `debug-mode` and `layout.json`)
  holds one line, `on` or `off`. No file means "not asked yet". Any other
  content counts as not asked, so a damaged file asks again rather than
  checking without consent.
- **Last check:** the file `update-checked` in the same folder holds the Unix
  time, in seconds, of the last successful automatic check. At startup, with
  the answer `on`, the app checks when the file is missing, unreadable, or
  more than 24 hours old, or in the future (a clock set back).
- **The check itself** reuses `update::fetch` and `update::read` on the same
  background thread pattern as `UpdateCheck::start`. Only the presentation
  differs: the automatic check shows the status-bar notice instead of the
  window, and shows nothing when up to date or on error.
- **Never in automation:** no prompt and no request when the app runs with
  `--screenshot`, in tests, or in the egui test harness. The prompt and the
  check start from the same place as the other first-frame work, behind the
  same guard that `--screenshot` already uses.
- The data folder failing to resolve or to be written disables the feature for
  the session: no prompt, no check, no error shown.

## Files expected to change

- `crates/nebula-app/src/update.rs`: saved answer, last-check time, automatic
  start and the notice.
- `crates/nebula-app/src/commands.rs`: `ToggleUpdateCheck` and its Help menu
  row.
- `crates/nebula-app/src/app.rs`: start at launch, first-launch dialog, status
  bar notice.
- `docs/site/src/install.md` and `docs/site/src/interface.md`: the prompt, the
  menu item and what is sent.

## Acceptance

- With no `update-check` file, the first launch shows the dialog; no request
  is made until **Check automatically**.
- **Not now** writes `off`; the next launch shows no dialog and makes no
  request.
- Closing the dialog writes nothing; the next launch asks again.
- With `on` and no `update-checked`, launch makes one request and writes the
  time; a second launch within 24 hours makes none.
- With `on` and a newer release, the status bar shows the notice and
  **Download** opens the release page. With no newer release, nothing shows.
- With `on` and no network, nothing shows, `update-checked` is not written,
  and the next launch tries again.
- **Check for updates at startup** in the Help menu shows the saved answer and
  flips it; the manual check works in every state.
- `--screenshot` runs and the test suite make no request and show no dialog.
- Unit tests cover reading and writing both files, the damaged-file case, the
  24-hour rule and the clock-set-back case, without network.

## Open decisions (owner)

Defaults are what this spec assumes.

1. **Frequency:** once a day at startup. Alternative: every launch.
2. **Notice:** status bar, dismissible, no "skip this version". Alternative: a
   dialog, or remembering dismissed versions.
3. **Dialog timing:** first launch after this version is installed, including
   for existing users upgrading from 0.6.x. Alternative: new installs only,
   which needs the installer to mark them and does not work on macOS.
4. **Windows installer checkbox:** not now.

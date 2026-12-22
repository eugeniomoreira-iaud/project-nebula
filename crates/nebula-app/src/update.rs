//! Help → Check for updates: asks GitHub for the latest release, only on request.

use std::path::{Path, PathBuf};
use std::sync::mpsc::{channel, Receiver};
use std::{fs, io};

use eframe::egui;

/// GitHub `owner/name`; changes with the repo rename (round 15 Task 7).
const REPO: &str = "eugeniomoreira-iaud/project-nebula";

#[derive(Debug, PartialEq)]
pub(crate) struct Answer {
    text: String,
    /// The release tag, when there is a newer version.
    pub(crate) tag: Option<String>,
    /// The release page, when there is a newer version.
    url: Option<String>,
}

#[derive(Default)]
pub(crate) struct UpdateCheck {
    pub(crate) pending: Option<Receiver<Answer>>,
    answer: Option<Answer>,
    /// The first-launch question is open.
    pub(crate) asking: bool,
    /// A newer version found by the automatic check, shown in the status bar.
    pub(crate) notice: Option<Answer>,
    pub(crate) auto: Option<Receiver<Result<Answer, String>>>,
    /// The per-user folder of the saved answer; `None` disables the feature.
    pub(crate) dir: Option<PathBuf>,
    /// The saved answer, cached so the per-frame menu build never reads the disk.
    pub(crate) auto_answer: Option<AutoCheck>,
}

const QUESTION: &str = "Nebula can ask GitHub once a day whether a newer version is out. \
Only the request itself is sent, and GitHub sees your IP address. You can change this later in the Help menu.";

/// Tests never read or write the real per-user folder.
pub(crate) fn data_dir() -> Option<PathBuf> {
    if cfg!(test) {
        None
    } else {
        crate::dev_log::data_dir().ok()
    }
}

pub(crate) fn unix_now() -> u64 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_or(0, |time| time.as_secs())
}

impl UpdateCheck {
    pub(crate) fn start(&mut self, ctx: &egui::Context) {
        if self.pending.is_some() {
            return;
        }
        let (tx, rx) = channel();
        let ctx = ctx.clone();
        std::thread::spawn(move || {
            let answer = fetch()
                .and_then(|json| read(&json, env!("CARGO_PKG_VERSION")))
                .unwrap_or_else(|error| Answer {
                    text: format!("Could not check for updates: {error}"),
                    tag: None,
                    url: None,
                });
            let _ = tx.send(answer);
            ctx.request_repaint();
        });
        self.pending = Some(rx);
        self.answer = None;
    }

    /// True when the saved answer is "check automatically".
    pub(crate) fn auto_on(&self) -> bool {
        self.auto_answer == Some(AutoCheck::On)
    }

    /// Asks the first-launch question, or starts the daily check when allowed.
    pub(crate) fn launch(&mut self, ctx: &egui::Context, dir: Option<&Path>, now: u64) {
        let Some(dir) = dir else { return };
        self.dir = Some(dir.to_owned());
        self.auto_answer = load_answer(dir);
        match self.auto_answer {
            None => self.asking = true,
            Some(AutoCheck::On) if due(dir, now) => self.start_auto(ctx, dir.to_owned(), now),
            Some(_) => {}
        }
    }

    /// Like `start`, but silent: a newer version becomes the status-bar notice,
    /// and only a successful check counts as the day's check.
    pub(crate) fn start_auto(&mut self, ctx: &egui::Context, dir: PathBuf, now: u64) {
        if self.auto.is_some() {
            return;
        }
        let (tx, rx) = channel();
        let ctx = ctx.clone();
        std::thread::spawn(move || {
            let _ = tx.send(finish_auto(fetch(), &dir, now));
            ctx.request_repaint();
        });
        self.auto = Some(rx);
    }

    /// Draws the notice in the status bar.
    pub(crate) fn notice_ui(&mut self, ui: &mut egui::Ui) {
        let Some(Answer {
            tag: Some(tag),
            url: Some(url),
            ..
        }) = &self.notice
        else {
            return;
        };
        ui.label(format!("Nebula {tag} is available ·"));
        ui.hyperlink_to("Download", url);
        if ui.small_button("×").clicked() {
            self.notice = None;
        }
    }

    /// Returns the error of a failed automatic check, for the developer log.
    pub(crate) fn show(&mut self, ctx: &egui::Context) -> Option<String> {
        let mut failure = None;
        if let Some(result) = self.auto.as_ref().and_then(|rx| rx.try_recv().ok()) {
            self.auto = None;
            match result {
                Ok(answer) if answer.url.is_some() => self.notice = Some(answer),
                Ok(_) => {}
                Err(error) => failure = Some(error),
            }
        }
        if self.asking {
            self.ask(ctx);
        }
        if let Some(answer) = self.pending.as_ref().and_then(|rx| rx.try_recv().ok()) {
            self.pending = None;
            self.answer = Some(answer);
        }
        let Some(answer) = &self.answer else {
            return failure;
        };
        let mut open = true;
        egui::Window::new("Check for updates")
            .open(&mut open)
            .collapsible(false)
            .resizable(false)
            .anchor(egui::Align2::CENTER_CENTER, egui::Vec2::ZERO)
            .show(ctx, |ui| {
                ui.label(&answer.text);
                if let Some(url) = &answer.url {
                    ui.hyperlink_to("Open the download page", url);
                }
            });
        if !open {
            self.answer = None;
        }
        failure
    }

    /// The first-launch dialog. Closing it saves nothing, so it returns next launch.
    fn ask(&mut self, ctx: &egui::Context) {
        let mut open = true;
        let mut choice = None;
        egui::Window::new("Check for updates automatically?")
            .open(&mut open)
            .collapsible(false)
            .resizable(false)
            .anchor(egui::Align2::CENTER_CENTER, egui::Vec2::ZERO)
            .show(ctx, |ui| {
                ui.set_max_width(360.0);
                ui.label(QUESTION);
                ui.horizontal(|ui| {
                    if ui.button("Check automatically").clicked() {
                        choice = Some(AutoCheck::On);
                    }
                    if ui.button("Not now").clicked() {
                        choice = Some(AutoCheck::Off);
                    }
                });
            });
        if choice.is_some() || !open || ctx.input(|input| input.key_pressed(egui::Key::Escape)) {
            self.asking = false;
        }
        let (Some(choice), Some(dir)) = (choice, self.dir.clone()) else {
            return;
        };
        // A folder that cannot be written disables the feature for the session.
        if save_answer(&dir, choice).is_ok() {
            self.auto_answer = Some(choice);
            if choice == AutoCheck::On {
                self.start_auto(ctx, dir, unix_now());
            }
        }
    }
}

/// One automatic check's result; only a good reply counts as the day's check.
fn finish_auto(reply: Result<String, String>, dir: &Path, now: u64) -> Result<Answer, String> {
    let answer = reply.and_then(|json| read(&json, env!("CARGO_PKG_VERSION")))?;
    let _ = mark_checked(dir, now);
    Ok(answer)
}

/// `curl` ships with Windows and macOS, so no HTTP crate is needed.
fn fetch() -> Result<String, String> {
    let mut curl = std::process::Command::new("curl");
    curl.args([
        "-fsSL",
        "--max-time",
        "10",
        "-A",
        "nebula",
        &format!("https://api.github.com/repos/{REPO}/releases/latest"),
    ]);
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        curl.creation_flags(0x0800_0000); // CREATE_NO_WINDOW
    }
    let output = curl.output().map_err(|error| error.to_string())?;
    if !output.status.success() {
        return Err(String::from_utf8_lossy(&output.stderr).trim().to_owned());
    }
    String::from_utf8(output.stdout).map_err(|error| error.to_string())
}

fn version(tag: &str) -> Option<[u64; 3]> {
    let mut parts = tag.strip_prefix('v').unwrap_or(tag).split('.');
    let mut next = || parts.next()?.parse().ok();
    let version = [next()?, next()?, next()?];
    parts.next().is_none().then_some(version)
}

pub(crate) fn read(json: &str, current: &str) -> Result<Answer, String> {
    let release: serde_json::Value =
        serde_json::from_str(json).map_err(|error| error.to_string())?;
    let tag = release["tag_name"].as_str().ok_or("no release tag")?;
    let latest = version(tag).ok_or_else(|| format!("unknown release tag {tag}"))?;
    let newer = latest > version(current).ok_or("unknown own version")?;
    // Only ever link to this repository, whatever the reply says.
    let url = release["html_url"]
        .as_str()
        .filter(|url| url.starts_with(&format!("https://github.com/{REPO}/")));
    Ok(if newer {
        Answer {
            text: format!("Nebula {tag} is available. You have v{current}."),
            tag: Some(tag.to_owned()),
            url: url.map(str::to_owned),
        }
    } else {
        Answer {
            text: format!("Nebula v{current} is up to date."),
            tag: None,
            url: None,
        }
    })
}

const DAY: u64 = 86_400;

/// The user's saved answer to "check for updates automatically?".
#[derive(Debug, PartialEq, Clone, Copy)]
pub(crate) enum AutoCheck {
    On,
    Off,
}

/// `None` means not asked yet (or the file is damaged).
pub(crate) fn load_answer(dir: &Path) -> Option<AutoCheck> {
    match fs::read_to_string(dir.join("update-check")).ok()?.trim() {
        "on" => Some(AutoCheck::On),
        "off" => Some(AutoCheck::Off),
        _ => None,
    }
}

pub(crate) fn save_answer(dir: &Path, answer: AutoCheck) -> io::Result<()> {
    fs::create_dir_all(dir)?;
    let text = if answer == AutoCheck::On { "on" } else { "off" };
    fs::write(dir.join("update-check"), text)
}

/// True when the last check is a day or more old, unreadable, or in the future.
pub(crate) fn due(dir: &Path, now: u64) -> bool {
    let last = fs::read_to_string(dir.join("update-checked"))
        .ok()
        .and_then(|text| text.trim().parse::<u64>().ok());
    last.is_none_or(|last| now < last || now - last >= DAY)
}

pub(crate) fn mark_checked(dir: &Path, now: u64) -> io::Result<()> {
    fs::create_dir_all(dir)?;
    fs::write(dir.join("update-checked"), now.to_string())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn reply(tag: &str) -> String {
        format!(
            r#"{{"tag_name":"{tag}","html_url":"https://github.com/{REPO}/releases/tag/{tag}"}}"#
        )
    }

    #[test]
    fn only_a_newer_release_is_offered() {
        let newer = read(&reply("v0.10.0"), "0.3.0").unwrap();
        assert!(newer.url.unwrap().ends_with("v0.10.0"));
        for tag in ["v0.3.0", "v0.2.9"] {
            assert_eq!(read(&reply(tag), "0.3.0").unwrap().url, None);
        }
    }

    #[test]
    fn bad_replies_are_errors_and_foreign_links_dropped() {
        assert!(read("{}", "0.3.0").is_err());
        assert!(read(&reply("dev-20261214"), "0.3.0").is_err());
        let foreign = r#"{"tag_name":"v9.0.0","html_url":"https://example.com/x"}"#;
        assert_eq!(read(foreign, "0.3.0").unwrap().url, None);
    }

    fn temp(name: &str) -> std::path::PathBuf {
        let dir = std::env::temp_dir().join(format!("nebula-update-{}-{name}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        dir
    }

    #[test]
    fn answer_round_trips_and_damage_means_not_asked() {
        let dir = temp("answer");
        assert_eq!(load_answer(&dir), None);
        save_answer(&dir, AutoCheck::On).unwrap();
        assert_eq!(load_answer(&dir), Some(AutoCheck::On));
        save_answer(&dir, AutoCheck::Off).unwrap();
        assert_eq!(load_answer(&dir), Some(AutoCheck::Off));
        for (text, want) in [("on\r\n", Some(AutoCheck::On)), ("yes", None), ("", None)] {
            std::fs::write(dir.join("update-check"), text).unwrap();
            assert_eq!(load_answer(&dir), want, "{text:?}");
        }
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn due_once_a_day() {
        let dir = temp("due");
        assert!(due(&dir, 1000));
        mark_checked(&dir, 1000).unwrap();
        assert!(!due(&dir, 1000 + DAY - 1));
        assert!(due(&dir, 1000 + DAY + 1));
        assert!(due(&dir, 999));
        std::fs::write(dir.join("update-checked"), "garbage").unwrap();
        assert!(due(&dir, 1000));
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn launch_asks_only_when_not_asked() {
        let ctx = egui::Context::default();
        let dir = temp("launch");
        let mut check = UpdateCheck::default();
        check.launch(&ctx, Some(&dir), 1000);
        assert!(check.asking && check.auto.is_none());
        save_answer(&dir, AutoCheck::Off).unwrap();
        let mut check = UpdateCheck::default();
        check.launch(&ctx, Some(&dir), 1000);
        assert!(!check.asking && check.auto.is_none());
        // On but checked today: no request either.
        save_answer(&dir, AutoCheck::On).unwrap();
        mark_checked(&dir, 1000).unwrap();
        check.launch(&ctx, Some(&dir), 1001);
        assert!(!check.asking && check.auto.is_none());
        let mut check = UpdateCheck::default();
        check.launch(&ctx, None, 1000);
        assert!(!check.asking && check.auto.is_none() && check.dir.is_none());
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn only_a_good_reply_counts_as_the_days_check() {
        let dir = temp("finish");
        assert!(finish_auto(Err("offline".into()), &dir, 5).is_err());
        assert!(finish_auto(Ok("{}".into()), &dir, 5).is_err());
        assert!(due(&dir, 5));
        let newer = finish_auto(Ok(reply("v9.0.0")), &dir, 5).unwrap();
        assert_eq!(newer.tag.as_deref(), Some("v9.0.0"));
        assert!(!due(&dir, 6));
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn a_failed_save_starts_no_check() {
        use egui_kittest::kittest::Queryable;
        let dir = temp("unwritable");
        std::fs::write(&dir, "a file where the folder should be").unwrap();
        let check = UpdateCheck {
            asking: true,
            dir: Some(dir.clone()),
            ..Default::default()
        };
        let mut harness = egui_kittest::Harness::builder().build_state(
            |ctx, check: &mut UpdateCheck| {
                check.show(ctx);
            },
            check,
        );
        harness.run();
        harness.get_by_label("Check automatically").click();
        harness.run();
        assert!(!harness.state().asking && harness.state().auto.is_none());
        std::fs::remove_file(&dir).unwrap();
    }
}

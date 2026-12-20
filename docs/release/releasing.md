# Releasing

1. Set `version` in the root `Cargo.toml` (`[workspace.package]`) and commit on
   `main`.
2. Tag and push the same version:

   ```
   git tag v0.1.0
   git push origin v0.1.0
   ```

`.github/workflows/release.yml` checks the tag against the crate version, builds
the Windows installer and portable zip and the universal macOS `.dmg`, and
publishes them to a GitHub Release named after the tag.

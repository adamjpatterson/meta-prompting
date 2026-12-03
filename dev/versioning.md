# Versioning and releases

This convention applies to future releases. Existing tags and historical validation records remain unchanged.

## Shared version

The three meta-prompting packages use one `MAJOR.MINOR.PATCH` version. Their `metadata.version` values in `skills/meta-prompting-{codex,opencode,claude}/SKILL.md` must agree, even when only one client changes. Those three fields are the authoritative package version; there is no separate repository version file. Release tags use `vMAJOR.MINOR.PATCH`, such as `v0.3.1`, and identify the commit containing the matching package versions.

The vendored graph skill retains its upstream version and license. Its version is independent of the meta-prompting packages.

## Choosing a version

Choose the largest applicable bump across all changes since the previous release. Reset lower components to zero when increasing a higher component.

| Change | Bump | Examples |
| --- | --- | --- |
| Compatible correction or refinement to an existing package | Patch | Fix quoting, recovery instructions, stopping guidance, scheduling timing, package references, display metadata, or a typo shipped inside a package |
| New supported capability | Minor | Add a client package, delivery option, or substantive inquiry capability |
| Incompatible change while the major version is zero | Minor | Rename an invocation or package, remove supported behavior, or change required client capabilities so an existing setup needs migration |
| Incompatible change after version 1.0 | Major | The same kinds of changes once a stable compatibility contract is declared |

Version zero means experimental development, not an absence of compatibility rules. Describe incompatible changes and migration steps explicitly. Move to `1.0.0` only through a deliberate decision that the supported installation, invocation, requirements, and inquiry behavior are ready for a stable compatibility contract. Version numbers do not certify reasoning benefit or universal client compatibility.

Changes confined to repository documentation, the knowledge graph, development tooling, validation records, or vendored development dependencies do not require a package version bump or release. If a documentation correction reveals that installed package instructions also need changing, classify the package change using the table. For example, adding the local validation command requires no bump; the next-minute Claude scheduling refinement fits a patch release.

Keep versions at the last release during ordinary development. Bump once when preparing the next release; do not increment for every commit or create an empty release solely to publish maintenance changes. The working tree or `main` can therefore contain unreleased package changes while still carrying the last released version. The version tag identifies the exact release snapshot.

## Release procedure

1. Compare the intended release with the previous release tag. Identify affected clients, select the version using the rules above, and summarize changes, migration requirements, and known limitations. Do not include unrelated working-tree changes in a release.
2. Update all three package version fields together. Update affected client guides and graph descriptions when behavior or requirements change; keep development details in `dev/`.
3. Run `dev/.venv/bin/python dev/check.py` and separately confirm that the three version fields match the intended tag. The current check command does not enforce version equality or version-to-tag agreement. For changes to delivery, continuation, counting, or stopping, perform bounded live checks in each affected client as described in [Maintenance](maintenance.md). Record observations and unavailable checks honestly; package validation alone is not live validation. Repository-only changes and version-field updates do not require live prompts.
4. Review the final diff and validation results. When committing the release is authorized, use `Release X.Y.Z` as the release commit subject, preserve the configured author, and include substantive co-author trailers according to `AGENTS.md`. Include the release summary and validation limitations in the commit body so they remain available without a hosting service.
5. Before tagging, verify the release commit contains the intended changes and matching versions, and that the tracked working tree and index are clean. Create an annotated `vX.Y.Z` tag on that commit with the release summary. Never move or overwrite an existing published release tag; correct a published release with a new version.
6. When publishing is authorized, follow the GitHub procedure below to push the release commit and its specific tag, publish a GitHub Release, and verify the published result. Report the version, commit, tag, release URL, checks performed, and any incomplete publication steps.

Writing or updating this convention does not itself authorize creating a release, committing, tagging, or pushing. Follow the user's requested scope; a request to make and publish a release authorizes the corresponding steps without a separate confirmation for each one.

## Publishing to GitHub

Publish releases to `adamjpatterson/meta-prompting` using Git and the GitHub CLI (`gh`). A release consists of the release commit on `main`, an annotated version tag, and a published GitHub Release with notes. Routine repository-only changes can be pushed without creating a version tag or GitHub Release.

Run each stage separately and inspect its result before continuing. The commands below are Bash examples; replace `X.Y.Z` with the chosen version. Start after the release preparation and commit steps above, with the release commit checked out on `main`. Verify that `origin` identifies this repository and `gh` is authenticated to the intended GitHub account with repository write access:

```bash
git remote -v
gh auth status
git fetch origin --tags
git status --short
git log --oneline origin/main..HEAD
```

Review every commit that would be published, not just the release commit. Confirm that the branch includes current `origin/main`; reconcile divergence without force-pushing, then repeat validation if the release content changes. If branch protection requires a pull request, merge the release preparation through that process first, check out the resulting `main` commit, and validate that snapshot before tagging. Include unexpected untracked files in the review even though Git's whitespace checks do not inspect them.

Prepare a UTF-8 Markdown notes file outside the tracked repository containing the changes since the previous release, affected clients, migration steps if any, checks performed, and known limitations or unavailable live checks. Use the same release summary in the commit, annotated tag, and GitHub Release; retain commit attribution separately. Set `release_notes` to that file's absolute path. These notes are curated; do not use generated commit lists as a substitute for describing behavior.

```bash
release_version=X.Y.Z
release_tag="v${release_version}"
release_commit=$(git rev-parse HEAD)
release_notes=/absolute/path/to/release-notes.md
git tag -a "$release_tag" "$release_commit" -F "$release_notes"
git push --atomic origin "${release_commit}:refs/heads/main" "refs/tags/${release_tag}:refs/tags/${release_tag}"
```

Before executing the tag command, confirm that neither a local nor remote tag with that name already exists and that all three package versions match `release_version`. The atomic push publishes the intended commit and only its release tag together; it does not push other local tags. If it fails, inspect the remote before proceeding. Do not force a branch or tag update. If resuming after partial publication, reuse the existing tag only after verifying its annotation and peeled commit match the intended release; do not rerun tag creation blindly.

After the push succeeds, compare the remote branch and peeled annotated tag commit with `release_commit`:

```bash
git ls-remote origin refs/heads/main "refs/tags/${release_tag}" "refs/tags/${release_tag}^{}"
```

Both `refs/heads/main` and the tag's `^{}` entry should identify the release commit immediately after publishing. If `main` has subsequently advanced, verify that the tagged commit remains in its history. Then publish the GitHub Release using the existing remote tag:

```bash
gh release create "$release_tag" \
  --repo adamjpatterson/meta-prompting \
  --verify-tag \
  --title "Release ${release_version}" \
  --notes-file "$release_notes" \
  --latest
gh release view "$release_tag" \
  --repo adamjpatterson/meta-prompting \
  --json tagName,name,isDraft,isPrerelease,publishedAt,url,body
```

Use `--latest` for the newest normal release; when deliberately publishing an older maintenance release, use `--latest=false`. Version-zero releases are normal releases under this convention, not automatically GitHub prereleases. Confirm the displayed tag, notes, publication time, and URL, with `isDraft` and `isPrerelease` both false. No custom binary assets or package archives are required for these instruction packages.

`--verify-tag` prevents GitHub CLI from creating a missing remote tag automatically. If release creation times out or fails after the push, inspect `gh release view` before retrying: the release may already exist. Leave the published commit and tag intact, report the incomplete step, and resume from the missing release-page operation. Correct notes on an existing release if needed, but fix released package content through a new version.

Command reference: [GitHub CLI release creation](https://cli.github.com/manual/gh_release_create) and [release inspection](https://cli.github.com/manual/gh_release_view).

## Installation source

Client guides currently install from `main`, which can include unreleased changes. For an exact released snapshot, use the release tag as the Git ref when obtaining the complete package folder; the Codex installer supports this through `--ref`. Preserve each client's destination and package layout. Existing installations are copies and require an explicit update; creating a tag does not update them automatically.

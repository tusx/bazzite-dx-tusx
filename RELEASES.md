# Version a tested Bazzite DX TUSX image

The version identifies one tested OS image by its immutable GHCR digest. A GitHub release also records the Git revision, package snapshot, signed DX base, lock hash and test run. Several package versions can use the same main commit. To deploy exactly what was tested, use the recorded digest with the [signature checks](README.md#signed-deployment-and-rollback).

## Version order

Use one sequence across stable and security releases. Each accepted upstream release increments the middle number once, even if upstream skipped several dates. The GitHub release number is independent of the DX date.

| Run kind | Example | When to use it |
| --- | --- | --- |
| `auto` or `tusx` at launch | v1.0.0 | First fully tested stable release |
| `patch` | v1.0.1 | Quick fix on the same DX base |
| `security` | v1.0.2 | Security channel fix |
| `upstream` | v1.1.0 | Newer signed upstream DX release |
| `rollback` | v1.1.1 | New corrective build using an earlier DX release |
| `tusx` | v2.0.0 | Next custom TUSX release |

After launch, `auto` selects an upstream increment for a newer stable base or a patch for the same base. It stops on a regression. Compare the proposed number with the last published version before approving. Security fixes advance only the patch number. A new TUSX series resets both lower numbers. An upstream increment resets the patch number.

## Automatic Latest releases

Builds stay manual by default. To opt in, the owner opens **Settings → Secrets and variables → Actions → Variables** after completing [release setup](README.md#release-controls). Confirm `ZERO_SPEND_CONFIRMED=true`, `IMAGE_CI=enabled` and `PROMOTE_STABLE=enabled`. Set `AUTO_FOLLOW=enabled` last. This authorizes both automatic delivery and GitHub versioning of new stable images. If Auto Follow is already enabled when this change merges, the next eligible automatic promotion can create a release, including `v1.0.0`. For per-version approval, set `AUTO_FOLLOW=disabled` before merging. Check pending and running jobs separately.

1. A push to main or the daily plan must build, sign, test the update and rollback in the VM and successfully promote a new stable image. Package maintenance alone, unchanged plans, capacity checks, manual builds and candidate tests cannot trigger automatic version publication.
2. **Version a tested image** runs from protected main [after the image workflow completes](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run). It checks the repository, image workflow, exact current revision, event, run and attempt. The signed image config must identify that attempt. Both the run's test tag and stable must resolve to its digest. The same signature, provenance, package, version and notes checks apply to automatic and manual releases.
3. The read-only job computes the `auto` version. The separate writer rechecks the evidence and rendered notes, creates a fresh tag, publishes a full release and explicitly sets [GitHub Latest](https://docs.github.com/en/rest/releases/releases#create-a-release). It reads back the Latest version, evidence and tag target. No duplicate is created on a retry. Manual security releases request `make_latest=false` and check stable remains Latest before and after publication.
4. Inspect **Actions → Version a tested image → Summary** and [Releases → Latest](https://github.com/tusx/bazzite-dx-tusx/releases/latest). The repository sidebar must have Releases visible to display the badge. `Latest` tracks the last numbered stable release. An emergency GHCR rollback does not rewrite GitHub release history.

**If versioning stops**, promotion may already have changed GHCR. Disable Auto Follow and review the promotion summary, run attempt, channel digest, release list and tags before retrying. If the image remains eligible and neither a release nor a tag exists, the owner can rerun the version workflow or use the manual preview below. Use a reviewed manual `rollback` for a corrective build on an older DX base. If the tag exists alone or Latest disagrees, inspect the records first. Never overwrite an existing tag or use an unverified draft to repair the sidebar. For an existing verified stable release with a wrong badge, check the digest and tag, then use **Releases → Edit → Set as latest release → Update release** on that stable release. Recheck Latest before resuming.

## Manual builds and releases

1. Review and merge the workflow changes. Keep `AUTO_FOLLOW` off to choose build time yourself. Run **Maintain package snapshots** on main. Review the selected base, advisories, hashes and package changes. Record the full package commit SHA. The [maintenance guide](SECURITY-UPDATES.md) explains how to pin or remove a group.
2. Run **Build and verify Bazzite DX TUSX** on main. Uncheck **Capacity check only**, keep bootstrap off and use the selected package SHA. For the first version use stable. Run with publication off for a rehearsal. Review the results before a fresh release run with publication enabled. The release run must pass the tests again. A test-only tag cannot become a numbered release.
3. Review the successful run and its VM logs. Check the old signed deployment, the exact candidate and the return to the old deployment. Verify the candidate's Secure Boot, kernel, package lock, required services, update timer and rollback evidence. Verify that any omitted optional tools match the intended exclusions. Inspect the final channel digest, signature and provenance. A failed, skipped or partially rerun build cannot qualify. Use a complete run.
4. Open **Actions → Version a tested image → Run workflow → main**. Enter the successful build run ID (the digits after `/runs/`), the full channel manifest digest including `sha256:`, and the release kind. Leave `publish_version` blank. The preview is read-only. Review the proposed version and evidence in the job summary.
5. Repeat the same inputs and enter that exact proposed version in `publish_version`. Only the owner can start or rerun a manual dispatch. It reruns the release checks, reserves a fresh Git tag and creates a GitHub release. It does not rebuild, sign, change any GHCR tag or update a machine. Verify the published notes, tag target and anonymous image digest. Keep the original test tag, digest, signature and attestation available.

**The tag is a record of a release that has already been promoted.** The production image workflow controls delivery to subscribers. A numbered release needs both test and production signatures, build provenance, the matching temporary run tag, a matching published channel and current package policy. Pre-snapshot images lack that evidence. VM checks do not establish hardware compatibility. Confirm real-device behavior separately before making hardware support claims.

If the tag is created but release creation fails, inspect both objects before retrying. The workflow refuses to reuse an existing tag or rewrite release history. Preserve the machine-readable comment in each release. Do not edit a release into a different build.

## Review or customize release notes

The [editable Markdown template](.github/release-template.md) controls both the read-only preview and the published notes. The first version lists the initial custom packages. Later versions compare the last **numbered** release across both channels, naming the previous channel. The version rules above still compare upstream direction against stable.

- The workflow rechecks the previous production signature, build provenance and exact lock at its recorded commit. Keep that image, DX manifest and config, evidence and lock available. Missing or inconsistent evidence blocks publication. A rejected image can supply a historical comparison without becoming eligible for a new release.
- Review the DX build and digest, RPM epoch, version, release and architecture, mergerfs pin, changed checksums and group policy. The package table covers custom additions. Consult upstream for details of changes inside DX. Use **Previous lock** and **Current lock** to inspect the full files.
- **Compare source changes** appears only when the image source revision changed. A package update can use the same main revision as the previous release. The verification section identifies the tested digest, source, snapshot, lock and build attempt.

### Edit the default layout

Before the next build, open **Code → .github → release-template.md → Edit this file**. Edit the prose, headings or order. Keep each double-braced field exactly once. Leave the hidden release record to the workflow. Use a new branch and an owner-reviewed PR. After merge, use the new source revision for the build. For a preview before publication, keep Auto Follow off and run **Version a tested image** with the publication field empty. The publication job checks that the notes match its verification job before it creates a tag.

### Add context to one version

1. Open the template and choose **Raw** to copy the Markdown into a local draft. Use the preview in the workflow summary to fill the fields. Add user-visible changes, known issues and recovery advice only when confirmed. Keep secrets and personal details out of all drafts and public notes.
2. For a PR list, use **Releases → Draft a new release**, select the proposed tag, intended target commit and previous tag, then choose **Generate release notes**. Copy the relevant items and discard the unsaved form. Never save a competing draft, reserve a tag or publish from this form. [GitHub's generator](https://docs.github.com/en/repositories/releasing-projects-on-github/automatically-generated-release-notes) groups PRs by [label rules](.github/release.yml). Use existing labels such as `bug`, `enhancement`, `accessibility` and `documentation`. Unmatched PRs appear under **Other changes**. The generator cannot infer package-only differences.
3. Publish through the verified workflow above. In **Releases**, find the version, click the pencil, add your reviewed context to the visible notes and click **Update release**. Keep the tag, channel, evidence and single hidden `tusx-release` comment intact. Review the [editing instructions](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) before changing published notes.

## Upstream regression

Pause automatic delivery and follow the [upstream recovery instructions](README.md#roll-back-a-dx-update). A recipe rollback updates the next build. It does not change a published tag or replace an installed deployment. For an emergency move of stable use **Security rollback** only after verifying the earlier signed digest. That operation does not allocate a version. For a fresh corrective build on an older base use `rollback`. Publish a new version instead of moving an existing Git tag.

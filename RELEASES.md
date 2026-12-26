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

## First release and all later builds

1. Review and merge the workflow changes. Keep `AUTO_FOLLOW` off to choose build time yourself. Run **Maintain package snapshots** on main. Review the selected base, advisories, hashes and package changes. Record the full package commit SHA. The [maintenance guide](SECURITY-UPDATES.md) explains how to pin or remove a group.
2. Run **Build and verify Bazzite DX TUSX** on main. Uncheck **Capacity check only**, keep bootstrap off and use the selected package SHA. For the first version use stable. Run with publication off for a rehearsal. Review the results before a fresh release run with publication enabled. The release run must pass the tests again. A test-only tag cannot become a numbered release.
3. Review the successful run and its VM logs. Check the old signed deployment, the exact candidate and the return to the old deployment. Verify the candidate's Secure Boot, kernel, package lock, required services, update timer and rollback evidence. Verify that any omitted optional tools match the intended exclusions. Inspect the final channel digest, signature and provenance. A failed, skipped or partially rerun build cannot qualify. Use a complete run.
4. Open **Actions → Version a tested image → Run workflow → main**. Enter the successful build run ID (the digits after `/runs/`), the full channel manifest digest including `sha256:`, and the release kind. Leave `publish_version` blank. The preview is read-only. Review the proposed version and evidence in the job summary.
5. Repeat the same inputs and enter that exact proposed version in `publish_version`. Only the owner can dispatch this workflow. It reruns the release checks, reserves a fresh Git tag and creates a GitHub release. It does not rebuild, sign, change any GHCR tag or update a machine. Verify the published notes, tag target and anonymous image digest. Keep the original test tag, digest, signature and attestation available.

**The tag is a record of a release that has already been promoted.** The production image workflow controls delivery to subscribers. A numbered release needs both test and production signatures, build provenance, the matching temporary run tag, a matching published channel and current package policy. Pre-snapshot images lack that evidence. VM checks do not establish hardware compatibility. Confirm real-device behavior separately before making hardware support claims.

If the tag is created but release creation fails, inspect both objects before retrying. The workflow refuses to reuse an existing tag or rewrite release history. Preserve the machine-readable comment in each release. Do not edit a release into a different build.

## Upstream regression

Pause automatic delivery and follow the [upstream recovery instructions](README.md). A recipe rollback updates the next build. It does not change a published tag or replace an installed deployment. For an emergency move of stable use **Security rollback** only after verifying the earlier signed digest. That operation does not allocate a version. For a fresh corrective build on an older base use `rollback`. Publish a new version instead of moving an existing Git tag.

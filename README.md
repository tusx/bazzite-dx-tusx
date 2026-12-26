# Bazzite DX TUSX

A single x86-64 KDE bootable OCI derivative of [Bazzite DX](https://github.com/ublue-os/bazzite).
**Experimental. No boot-tested release is claimed by this source tree.**
Use only a promoted digest with verifiable release evidence.

The signed DX base supplies the kernel, AMD firmware and Mesa, Plasma,
KDE Connect, NFS utilities, Waydroid, Docker, Podman and Quadlet, QEMU,
libvirt, virt-manager, Flatpak Builder, btop and fastfetch. Build checks
check packaged kernels and firmware classes, audio, networking and the
KDE session. Recovery prerequisites include the NFS client, Python 3.11
or later, rsync, OpenSSH client, tar, Flatpak, zstd and findmnt. These
checks do not certify physical hardware or user applications. Add signed Fedora packages for
Syncthing, Node.js and npm. Install the checksum-pinned upstream mergerfs
distribution for administrator mounts, excluding its setuid helper.
Avoid running two Syncthing instances on the same folders.
No drives, exports, accounts, login sessions, networks or fan policies
are configured. Use user-managed applications and containers for other
development tools. Keep per-device configuration outside this repository.

## Kernel readiness for Easy Anti-Cheat

Epic's [Fortnite Linux beta](https://onlineservices.epicgames.com/news/eac-linux-v2-brings-fortnite-to-linux-in-beta)
includes Bazzite. Its [Linux v2 requirements](https://onlineservices.epicgames.com/news/introducing-easy-anti-cheat-linux-v2)
recognize Universal Blue kernel signing for Bazzite and derivatives.
This image has no separate game certification. Eligibility can change.

- Each build compares SHA-256 hashes of every packaged `vmlinuz` and its
  config before and after customizing the verified DX base. It requires
  EFI boot support, module signing, AMD IOMMU, TPM, lockdown and BPF
  support, BPF in the default LSM list and the upstream diagnostic.
- The existing candidate boot checks Secure Boot with shim validation,
  verifies the running kernel version's packaged image against the pinned
  Universal Blue certificate and requires active BPF LSM with no unsigned
  module taint. A missing capability or signing key rotation blocks
  promotion pending review. No extra build or VM boot is needed.
- On the physical machine, run [`ujust check-anticheat`](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/system_files/desktop/shared/usr/share/ublue-os/just/96-bazzite-anticheat.just)
  after installation and after updates. Review the local administrator
  prompt and results for Secure Boot and trusted keys, TPM 2.0 and measured
  boot, IOMMU without passthrough, lockdown, kexec and module policy.
  CI cannot verify those physical settings or game access.
- Only if changes are required, review the proposed boot arguments and
  recovery plan before separately authorizing `ujust check-anticheat --set-kargs`.
  Reboot after applying changes and rerun the diagnostic. The recipe leaves
  boot arguments and firmware settings alone and installs no anti-cheat service.

## Choose what gets built

**Manual by default.** Merging code or a lock does not start an image
build unless the owner enables Auto Follow. A skipped workflow entry
can still appear. Daily package maintenance can advance a data-only branch independently of builds.

In GitHub, open **Settings → Secrets and variables → Actions → Variables**.
Choose **New repository variable**, or the pencil beside an existing one,
enter the name and value, then save. These are repository variables.
Keep signing secrets in their existing protected environments.

| Variable | Effect |
| --- | --- |
| `ZERO_SPEND_CONFIRMED=true` | Required after verifying the free public runner and billing setup. |
| `IMAGE_CI=enabled` | Allows proposals and image planning. |
| `AUTO_FOLLOW=enabled` | Opt in to main push and daily builds. Each new automatic stable promotion also gets a numbered GitHub Latest release. Delete it or set `disabled` for manual builds. Only exact lowercase `enabled` opts in. |
| `PROMOTE_STABLE=enabled` | Allows a verified release. It cannot start a build by itself. Use `paused` for an incident hold. |
| `FOLLOW_DX` | Unset or `enabled` tracks compatible signed DX stable updates in `packages` by default. Set `disabled` to freeze the base while checking RPMs. |
| `FOLLOW_PACKAGES=enabled` | Automatic builds use the latest verified `packages` snapshot. Otherwise they use main's reviewed lock. |
| `SECURITY_CHANNEL=enabled` | Allow a separate owner-dispatched `:security` channel. No automatic security publishing. |
| `AUTO_MERGE_LOCKS=enabled` | Optional merge of an owner-approved RPM-only main PR while following. Independent of daily data branch updates. |

**Build once.** As `@tusx`, check the intended merge SHA on main. Go to
**Actions → Build and verify Bazzite DX TUSX → Run workflow**, select
**main**, uncheck **Capacity check only** and leave **bootstrap** off
for an existing release. In `package_snapshot` leave the field blank for
the reviewed main lock, type `latest` to follow the current verified
package head for this run, or enter its full historical package commit SHA.
Choose `stable` or `security` under `release_channel`. Leave
**Publish the verified build to the selected channel**
unchecked to test a candidate, or check it to authorize publication
after all gates pass. Click **Run workflow**. Check the run's SHA.
Only the owner can dispatch or rerun a manual build. Unchanged inputs
still skip the build. A candidate-only test uploads a signed test image
and leaves stable untouched. A later release dispatch runs fresh checks.

**Follow or freeze the public channel.** To automatically deliver future
reviewed changes, verify current main, set `PROMOTE_STABLE=enabled` and
set `AUTO_FOLLOW=enabled`. Turn Auto Follow off before merging if you
want to choose exactly when to build again. Variable changes do not
cancel queued or running jobs. Review those separately. Existing machines
tracking `:stable` still receive any release published manually.
A machine tracking a digest stays on that digest until switched.

**Version a promoted image.** With Auto Follow and promotion enabled,
a successful automatic stable promotion triggers [automatic versioning](RELEASES.md#automatic-latest-releases).
Check **Actions → Version a tested image** and the [Latest release](https://github.com/tusx/bazzite-dx-tusx/releases/latest).
A manual image dispatch always uses [manual versioning](RELEASES.md#manual-builds-and-releases).
Copy `build_run` and `image_digest` from the verified promotion summary.
Choose `release_kind` and leave `publish_version` blank to preview. Only
the owner can confirm the exact proposed version after the full run passes.
The first eligible stable release is `v1.0.0`. GitHub releases record
tested digests without moving either GHCR channel.

## Release controls

The [Universal Blue template](https://github.com/ublue-os/image-template)
is adapted for one image. There is no ISO or pull-request job. Only
main pushes, manual runs on main and daily plans on main can build an image.
The pipeline is off until configured. Review workflow and signing changes
before merging. Protect main and both GitHub environments against other
branches, unreviewed changes and unauthorized deployments.

1. Confirm public repository visibility, standard GitHub-hosted Linux
   capacity, zero spending limits and current [Actions](https://docs.github.com/en/actions/concepts/billing-and-usage)
   and [GHCR](https://docs.github.com/en/billing/concepts/product-billing/github-packages)
   pricing. The workflow uses no caches, paid runners or Actions artifact
   uploads. Verify the pinned actions are allowed and job-scoped contents,
   packages, attestations and OIDC permissions are available. Keep the
   registry package public for anonymous guest pulls. New packages may
   need a visibility change after the first candidate upload.
2. Provision two independent Cosign key pairs out of band. Keep private
   material outside worktrees. Configure the candidate environment secret
   `TEST_SIGNING_SECRET` and release environment secret `SIGNING_SECRET`
   as raw Cosign private PEMs with an empty passphrase,
   per the [template signing instructions](https://github.com/ublue-os/image-template#readme).
   Store the respective base64-encoded public PEMs as repository secrets
   `TEST_PUBLIC_B64` and `RELEASE_PUBLIC_B64`. Distribute the release
   verification key and its SHA-256 fingerprint through a trusted channel.
   Never trust the candidate key on installed systems.
3. After the one-time billing and public-runner checks, set repository
   variable `ZERO_SPEND_CONFIRMED=true`. Leave `IMAGE_CI` and
   `PROMOTE_STABLE` unset. Dispatch the default capacity-only job on main.
   This checks KVM, RAM and disk after any needed runner cleanup. It needs
   no signing secrets, builds nothing and cannot publish. Only the owner
   can enforce billing limits. Revoke the confirmation if terms change.
4. After signing setup, set `IMAGE_CI=enabled`. Dispatch with
   `capacity_only=false` and `bootstrap=true` for the first VM test
   without stable. Leave `allow_release=false`. The signed DX base is
   the first prior boot. A first-time registry denial permits a unique
   test tag only on this explicit bootstrap path. Watch the public-pull job
   and make the package public if needed. It checks the manifest anonymously
   every 30 seconds for up to 20 minutes. If that fails, retry failed jobs
   on the same run after fixing visibility to reuse the uploaded digest.
   An existing stable tag or an ambiguous final registry lookup blocks
   bootstrap. Inspect all evidence.
5. Only after release approval, set `PROMOTE_STABLE=enabled`. The first
   release needs another full initial dispatch with `allow_release=true`.
   Scheduled and main push jobs require the additional Auto Follow opt-in.
   Manual runs require explicit release permission each time.
   Existing stable signatures are mandatory after bootstrap. No calendar
   renewal is required. GitHub can [disable the schedule after 60 inactive days](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows).
   Re-enable it if that happens. Update pinned inputs when dependencies or
   roots change.

### Maintain packages without publishing

[The main lock](build_files/inputs.lock.json) pins the signed DX digest,
Fedora version, added RPMs including dependencies by exact name, epoch,
version, release, architecture and SHA-256, plus the mergerfs archive
and license. Keep write access limited to the owner and designated
collaborator. Enforce owner review of the latest push on protected main
and main-only signing environments. Do not grant bypass privileges.

With CI enabled and no incident hold, **Maintain package snapshots**
runs daily on main. It also accepts an owner dispatch from **Actions →
Maintain package snapshots → Run workflow → main**. Keep all inputs
at their defaults for normal discovery. The bot follows signed DX stable
by default. It checks the manifest, configuration digest, bootable Linux
x86-64 platform, Fedora major, release version and creation time. Changed
bases must advance both version and timestamp. A major transition or an
ambiguous replacement needs manual review. Only pinned inputs enter
`packages`. No upstream workflow or source tree is merged.

1. A read-only resolver verifies the base and uses
   [DNF5 store](https://dnf5.readthedocs.io/en/latest/commands/install.8.html)
   to download the complete transaction without installing it. It checks
   RPM signatures against the Fedora release key in DX and evaluates
   [package advisories and exclusions](SECURITY-UPDATES.md). The daily
   run can pull a full base. Mergerfs pins only change through main review.
2. A separate writer validates the result and advances the `packages`
   branch by fast-forward. That branch has its own root and contains
   only `build_files/inputs.lock.json`. The first run seeds the history.
   Unchanged snapshots need no new commit. An invalid branch, unverified
   bot signature, unexpected tree or stale parent stops the update. This
   process neither merges code into main nor changes a published tag.
3. For package changes, use `remove_packages` or `restore_packages` with
   a comma-separated selection of `nodejs`, `syncthing`, `mergerfs`.
   For restores also set `restore_snapshot` to `main`, a full package SHA
   for an earlier selection, or `latest` for fresh resolution and removal
   of a hold. If a held package becomes unsafe, maintenance removes
   that group until an owner explicitly restores it. Do not combine these
   operations with a main proposal.
   Check the new commit and lock hash in the run summary. Select that
   exact commit in **Build once** to test it.
4. Image jobs run only reviewed main code. The package branch is read
   strictly as data. A requested snapshot must be a verified bot commit
   in package history containing the canonical single lock. Its archive
   pin must agree with main. The build checks the exact snapshot and hashes,
   offline RPM transaction, signatures and allowed changes. Missing inputs
   stop the build. The VM checks the installed lock. An advisory check
   runs before planning and again after VM tests. A moving `latest` head
   invalidates the pending release. An explicit SHA remains fixed.

### Pause or retire upstream sync

**Maintain package snapshots** is a [separate workflow](https://github.com/tusx/bazzite-dx-tusx/actions/workflows/propose-inputs.yml). Disabling it also pauses Fedora advisory checks in maintenance, manual package edits and DX rollback or resume dispatches. The image, version and emergency rollback workflows remain independent. Already published images and installed update timers stay in place.

- **Freeze only DX** in **Settings → Secrets and variables → Actions → Variables** by setting `FOLLOW_DX=disabled`. RPM maintenance continues. Delete that variable or set it to `enabled` to track compatible DX releases again. A recorded DX rollback hold still requires explicit resume.
- **Pause all sync** under **Actions → Maintain package snapshots → … → Disable workflow**. If image Auto Follow is enabled, disable it separately to stop automatic image builds.
- **Stop a running sync** by opening that run and choosing [Cancel workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/cancel-a-workflow-run). Check queued runs and the latest `packages` SHA afterward. Cancellation cannot undo a completed commit.
- **Restart sync** from the same workflow page with [Enable workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows). Review the variables and package head before the next schedule or manual run.
- **Delete a run** with the run's **… → [Delete workflow run](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/delete-a-workflow-run)** only when eligible and no longer needed. This removes evidence and leaves the schedule in place. Retain every run needed for versioning and recovery.
- **Retire the bot permanently** by disabling it first. Have the collaborator open **Code → .github → workflows → propose-inputs.yml → … → [Delete file](https://docs.github.com/en/repositories/working-with-files/managing-files/deleting-files-in-a-repository)** on a new branch and submit an owner-reviewed PR. Review workflow-dependent tests and docs in that PR. Preserve the `packages` history and signing records for verification and recovery. Restoring the workflow later requires another reviewed change.

### Roll back a DX update

Use this for a regression in the current `packages` base. It restores
the exact earlier lock in a new commit without rewriting history. Protect
`packages` against deletion and force pushes. The verified bot commit
message carries the hold and rejected digests. Losing that history loses
these controls. Keep an independent record of affected releases.

1. Disable Auto Follow and set `PROMOTE_STABLE=paused`. Review queued
   and running jobs. Record the full **current** `packages` SHA and its
   `base` digest from `build_files/inputs.lock.json`. Identify a known-good
   earlier package SHA. If the first snapshot imported a regression,
   use `main` for the earlier reviewed main lock when compatible.
2. As the owner, open **Actions → Maintain package snapshots → Run workflow
   → main**. Select `dx_action=rollback`. Enter the current SHA in
   `expected_packages`, the current affected `sha256:…` base in
   `expected_dx`, and the good full SHA or `main` in `rollback_to`. Leave
   other inputs at defaults. The target must have an earlier signed DX
   version and timestamp, matching Fedora major, reviewed mergerfs pin and
   matching manual omissions and holds. Stale inputs, missing pinned files
   or failed advisory checks stop the operation. Never substitute an
   unverified mirror or bypass the checks.
3. Inspect the new snapshot SHA, base and lock hash in the summary. The
   hold survives scheduled runs and variable changes. Ordinary maintenance
   checks the held lock without advancing it. Only explicit owner builds
   on that base are eligible. Use **Build once** with that SHA and
   publication off. Inspect the signed candidate and VM results. Once
   cleared, keep Auto Follow off, restore `PROMOTE_STABLE=enabled` and
   authorize a fresh verified release if needed.
4. To resume, verify a corrected DX stable version newer than the
   rejected release. Leave `FOLLOW_DX` unset or `enabled` and take
   `PROMOTE_STABLE` out of `paused` (use `disabled` to keep publication
   blocked). Run the same maintenance workflow with `dx_action=resume`,
   the **new current** `expected_packages` SHA, the fixed upstream stable
   digest in `expected_dx` and `rollback_to` blank. Review the fresh lock
   before testing. Previously rejected digests remain blocked for main,
   historical selections, versioning and emergency recovery targets.

**Published images and installed machines are separate.** For an affected
stable tag use [emergency rollback](#emergency-security-rollback). Run the
read-only check first. This can recover an earlier retained stable release
from before snapshot tracking if its release signature, base, revision
and GitHub provenance verify and the base is allowed. Those older images
cannot receive a new numbered release. If no safe image exists, keep the
pause and prepare a correction. For a machine already updated, follow
[local recovery](#recover-a-machine-that-already-booted-the-affected-release)
and verify the previously booted deployment before resuming updates.
A package rollback never changes an installed deployment or a public tag.

### Main lock changes and incident holds

To propose a previous main lock, run **Maintain package snapshots** on
main with a full reviewed first-parent main SHA in `from_main`. Leave
the other fields empty. To propose the current resolved data as a main
lock instead, leave the SHA blank and check **Also propose a main lock
PR branch**. Inspect the compare link, expected main and branch SHAs
and exact one-file diff. Have `1tera-byte` open the PR so the sole
code owner `@tusx` can independently approve and merge. Stop on any
mismatch. No historical workflow is run.

For an optional assisted merge, enable `AUTO_FOLLOW`, `AUTO_MERGE_LOCKS`
and promotion. Approve the exact PR head as owner in **Files changed →
Review changes → Approve → Submit review**. Repeat the main proposal
dispatch with its checkbox checked. A new resolution must reproduce
the exact tree. The writer checks the signed bot commit, current protected
main parent, CODEOWNERS, clean single-file PR and latest owner approval.
Only RPM version changes with identical package membership qualify.
All other main changes need a human merge. Bot PR creation and approval
can remain disabled. The ordinary [merge API](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)
pins the PR head, but cannot atomically pin main. Avoid concurrent edits.
On failure recheck both parents and the tree. A [bot merge](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow)
normally suppresses the push run. The next eligible plan checks main.

**During an incident** set `PROMOTE_STABLE=paused` and disable Auto Follow.
This stops daily maintenance, main proposals, assisted merges, automatic
builds and normal publication to either channel. Explicit owner package
edits and candidate tests remain available. To recover a package during
the hold, use the restore fields with a verified package SHA. Review
the result and run **Build once** on that exact snapshot with publication
off. If a full historical main lock is needed, have the collaborator
follow first parents from current main in GitHub, use **Browse files →
build_files → inputs.lock.json → Raw** at the verified revision and
copy only that file into a fresh branch from main. Compare the blob
and submit an owner-reviewed single-file recovery PR. Keep the hold
set while testing. After remediation, review main, restore promotion,
run a fresh owner release and only resume Auto Follow if desired.

### Optional security channel

For a separately distributed update, set `SECURITY_CHANNEL=enabled`,
select a verified lock in **Build once**, choose `security` and leave
bootstrap off. Test with publication off first. Review the package
changes and advisories. To publish, run a fresh owner dispatch with
the intended exact snapshot and publication on. Normal release controls
must be enabled. Only `:security` moves. On first use a signed stable
release supplies the VM rollback baseline. Subsequent runs use the prior
security release. Security is an owner-selected image channel, not a
guarantee that every component change fixes a vulnerability.

Clients must opt in separately by verifying the security release claims
and switching the signed origin to `"$image:security"` using the same
checks below. Both tags share the repository release key. The host policy
trusts the repository and does not enforce channel annotations itself.
Check channel, digest and provenance independently. Emergency tag rollback
below is **stable only** and rejects security-only releases. For an affected
security release, hold updates, switch clients to an earlier verified
security digest, then test and publish a corrected security image through
a fresh authorized run after remediation. Disabling security publication
does not remove an existing tag or change client tracking.

### When the image rebuilds

With Auto Follow enabled, a push limited to `.github/CODEOWNERS`,
`README.md`, `RELEASES.md` and `SECURITY-UPDATES.md` skips the workflow. Every other path counts, including license files,
`NOTICE`, scripts, workflows and new files. Mixed pushes still run the
planner. Keep these exceptions aligned with the workflow if the
build context changes.

Eligible image checks verify the locked upstream digest and the selected
channel's release signature. The planner verifies the base, source revision,
snapshot, channel and lock hash against signed claims before comparing trees.
Identical inputs and source revision skip the build immediately.
For a different revision, the planner fetches just the signed commit
from the public repository and compares both committed trees. Changes
limited to the same four paths also skip the build. The release retains its
original signed revision and provenance. Use that revision for verification.

A changed snapshot or lock hash, other source differences, incomplete labels
or unavailable Git history request a full build. A failed signature or
claim check stops the run. The final freshness check still requires the
exact main revision, so even a documentation merge during a build can
block promotion. The next eligible plan rechecks the outstanding changes.

### Isolation and remaining risks

The resolver, branch writer, image builder, provenance job, test signer,
VM and release signer run on separate ephemeral GitHub-hosted runners.
Package execution receives no repository write token, signing keys,
workspace mount or Actions environment. Only the branch writer can edit
repository contents. Its token has repository-wide contents permission,
so branch protection remains essential. The builder has package write
permission for its later GHCR upload. It gets no OIDC, attestations write
or signing environment. The upload step authenticates after the offline
build. A separate job verifies the public digest and attests it without
executing the image. Only the protected signer jobs receive private keys.

The VM job has read-only permissions. The prior signed image installs
onto a temporary disk with privileged Podman on that disposable runner.
QEMU receives public verification material and test instructions, no
host share, credentials for publication or private keys. Only the first
boot has outbound networking for the signed switch. Candidate and
rollback use [restricted user networking](https://www.qemu.org/docs/master/system/invocation.html)
with no forwarding. The test cannot prove arbitrary software is benign.
A compromised prior installer, container or hypervisor escape could
affect the ephemeral job, including the builder's later registry upload
or the VM's test evidence. Review sources and monitor retained releases.

### Release verification

The workflow checks upstream signatures and transparency log proofs with
Cosign and builds from the exact digest in a fresh allowlisted context.
It reports build time, local size, available disk and compressed layer
bytes. A candidate gets GitHub build provenance and a test signature.
The pinned Cosign version writes legacy signature attachments for
containers/image and records signatures in the public transparency log.
A separate credential-free guest boots a disposable loopback disk under
KVM with Secure Boot and the Universal Blue certificate. Three distinct
boots must report the exact prior, candidate and rolled-back prior digests.
The guest checks enforcing SELinux, the update timer, firewall and display
manager. It also exercises a temporary mergerfs mount on the candidate.
Failure to boot, a timeout or a missing check blocks release. This tests
virtual hardware only. The VM needs KVM, 8 GiB guest RAM, 10 GiB available RAM and 44 GiB
free on the ephemeral runner. The build checks for 32 GiB. Runners skip
template cleanup when each checked location (workspace, temporary storage
and container storage) has at least 80 GiB free. Capacity checks still run.
Standard runner capacity is not guaranteed.

Only after VM success can the release job recheck the source, upstream,
prior digest, test signature and workflow-bound provenance, sign the
candidate with the release key and copy its exact manifest to the selected tag.
Retain prior test tags, manifests, signatures and attestations. Restrict
package writes to the pipeline. Repository-scoped signature verification
alone cannot prevent replay of an older signed digest.

## Signed deployment and rollback

Only after independent approval, recovery testing and a successful release,
verify the public release key fingerprint and the reviewed source revision.
Use a clean compatible Bazzite deployment with Secure Boot enrolled,
SELinux enforcing, no local layering, no staged deployment and enough
space to retain the current deployment. Review `bootc status --json`
and `rpm-ostree status` first. These examples use the release digest,
base digest, main revision and independently verified key as inputs.
For snapshot-aware releases, also obtain the expected `lock_sha` (a
`sha256:` digest of the exact canonical lock), `snapshot` (`main` or the
full package commit SHA) and `channel` (`stable` or `security`). Verify
them against the reviewed source and release evidence. Pre-lock releases
only have the base and revision claims.

```bash
image=ghcr.io/tusx/bazzite-dx-tusx
cosign verify --new-bundle-format=false --key "$release_key" \
  -a "base=$base_digest" -a "revision=$revision" \
  -a "lock=$lock_sha" -a "snapshot=$snapshot" -a "channel=$channel" "$image@$digest"
gh attestation verify "oci://$image@$digest" --repo tusx/bazzite-dx-tusx \
  --signer-workflow tusx/bazzite-dx-tusx/.github/workflows/image.yml \
  --source-ref refs/heads/main --source-digest "$revision" --deny-self-hosted-runners
```

Stop on any failure. On the approved destination only, pin the current
deployment after checking its index, install the exact-repository policy
and use [bootc switch](https://github.com/bootc-dev/bootc/blob/main/docs/src/man/bootc-switch.8.md).
The helper preserves other policy scopes and rejects conflicting trust.

```bash
sudo ostree admin pin 0
sudo bash ci/trust.sh "$release_key" "$fingerprint"
sudo bootc switch --retain --enforce-container-sigpolicy "$image:$channel"
bootc status --json | jq -e --arg digest "$digest" '
  .status.staged.image | .imageDigest == $digest and .image.signature == "containerPolicy"'
```

Do not reboot if the staged digest or signature policy differs. After an
approved reboot confirm the booted digest, rollback entry, enforced policy
and enabled, active `uupd.timer`. Tracking stable keeps automatic atomic
updates available. A permanent digest target would prevent normal upgrades.
Use the previous boot entry for recovery or review the rollback deployment
and use [bootc rollback](https://github.com/bootc-dev/bootc/blob/main/docs/src/man/bootc-rollback.8.md)
before an approved reboot. A rollback changes deployment order and can
discard a pending update. Resolve or withdraw a faulty release before
automatic updates re-stage it. Retain the pinned known-good deployment.

### Terminal updates for machines already tracking stable

First inspect `bootc status --json` and verify the intended new signed
digest and provenance as above. Avoid concurrent update transactions.
Use [bootc upgrade](https://github.com/bootc-dev/bootc/blob/main/docs/src/man/bootc-upgrade.8.md)
to check, then stage only after approval.

```bash
sudo bootc upgrade --check
sudo bootc upgrade
bootc status --json
```

Verify the exact staged digest and `containerPolicy` before a planned
reboot. Check the booted and rollback digests afterwards. For a deliberate
freeze on a retained release, use the verified digest switch described
below and switch back to signed `:stable` after remediation.

### Pin or follow on one machine

These commands assume a compatible x86-64 atomic host, working Secure
Boot and the verified repository-specific release policy above. Keep
a known-good deployment pinned. Verify the chosen digest and provenance
again before each change. Choose one interface and one target at a time.
No source checkout is needed to switch an already trusted installation.

| Goal | Bazzite with bootc | Compatible Silverblue with rpm-ostree OCI support |
| --- | --- | --- |
| Inspect | `bootc status --json` | `rpm-ostree status -v` |
| Select a verified release | `sudo bootc switch --retain --enforce-container-sigpolicy "$image@$digest"` | `sudo rpm-ostree rebase "ostree-image-signed:docker://$image@$digest"` |
| Follow verified stable | `sudo bootc switch --retain --enforce-container-sigpolicy "$image:stable"` | `sudo rpm-ostree rebase "ostree-image-signed:docker://$image:stable"` |
| Stage an update while following | `sudo bootc upgrade` | `sudo rpm-ostree upgrade` |
| Select the prior deployment | `sudo bootc rollback` | `sudo rpm-ostree rollback` |

This changes the OS deployment. It is not a per-package install.
For [rpm-ostree signed origins](https://coreos.github.io/rpm-ostree/container/)
confirm the signed origin and staged digest using `rpm-ostree status -v`.
For bootc confirm `containerPolicy` and the staged digest. Stop if trust,
compatibility, the origin or the digest cannot be verified. Review the
staged deployment before rebooting, then verify the booted digest and
rollback entry. Host commands do not change public tags or repository CI.

## Emergency security rollback

Use this for a vulnerable package or image when the release key, GitHub
account, workflow and registry are still trusted. It moves the public
`stable` tag to a retained release. It does not delete images, rebuild
packages, revoke old signatures, reboot hosts or undo data changes.
If the signing key, CI or a live host might be compromised, isolate it,
preserve evidence and recover from trusted media. Rotate affected keys
and credentials from a clean system and re-establish trust independently.

### Restore the public channel

1. Set the repository variable `PROMOTE_STABLE=paused`. Leave it paused
   through remediation. This blocks automatic push and scheduled plans
   and prevents normal promotion. Manual capacity checks and candidate
   verification remain available. Review pending and running release
   jobs first. A variable change does not stop an existing job.
2. Record the affected stable digest and select an earlier known-good
   digest from successful release records. Check the exact component
   versions against trusted advisories, including Fedora RPM builds,
   the upstream base and the pinned mergerfs distribution. A signature
   establishes origin. Review safety separately. If no suitable prior
   release exists, keep the hold and prepare a corrected build.
3. As the repository owner, dispatch **Security rollback** on `main`.
   Enter the complete `sha256:` digests in `expected_bad` and `known_good`.
   Leave `apply` off for the read-only check. Both manifests must match
   their release-key signatures, signed base and revision claims and
   hosted GitHub build provenance from this repository's image workflow
   on main. The target must have an earlier build timestamp. Tags,
   candidate-only signatures and unrelated repositories do not qualify.
4. After reviewing the check, dispatch again with the same digests and
   `apply` on. Only the owner may start or rerun recovery. The write job
   uses the release environment and shares the image release concurrency
   group. It rechecks both releases, main, the job's pause setting and
   current stable before copying the verified manifest. It checks the
   resulting digest anonymously. No signing keys are used.
5. Verify stable independently after any write attempt, including a
   timeout. GitHub supplies variables to jobs and the tag update sends
   `If-Match`. Do not rely on live variable refresh or atomic registry
   enforcement. Keep the hold unchanged and exclude other tag writers.
   Use a fresh dispatch after changes. Keep the release records, keys
   for public verification, attestations and manifests available.

### Recover a machine that already booted the affected release

Keep the host offline during recovery where possible. On a trusted
system check `bootc status --json` for booted, staged and rollback digests.
Hold `uupd.timer` and any other automatic OS updater before proceeding.
Record its prior state first. With approval, use
`sudo systemctl mask --now uupd.timer`. Check running updates separately. Never
interrupt an active deployment transaction.

Verify the chosen digest and its original release revision as described
above. If the rollback entry is that exact verified deployment, use
`sudo bootc rollback` and inspect the boot order before an approved
reboot. Otherwise use the signed switch procedure with
`"$image@$digest"` and `--enforce-container-sigpolicy`, checking the
staged digest before rebooting. Keep Secure Boot and SELinux enforcing.
An older stable tag alone may not trigger an automatic downgrade.

Confirm the booted digest, policy, services and package versions after
reboot. On a trusted host, use `rpm -q` with the affected package names
and compare the installed builds with the fixed versions in the advisory.
For bundled software such as mergerfs, verify the pinned archive and
checksum in the release revision's lock (or `ci/context.sh` before locks). A rollback can restore an earlier `/etc`, including timer settings.
Recheck the hold before reconnecting. Persistent data, containers,
Flatpaks and application state need separate assessment.

Fix the affected inputs and verify the replacement versions and VM
results with promotion paused. After review, re-enable promotion with
`PROMOTE_STABLE=enabled` and put the corrected build through the full
release process. Verify the promoted digest before resuming signed
`:stable` tracking. Restore the intended updater settings and confirm
the timer is enabled and active. A digest-pinned host needs an explicit
switch back to the channel.

## Development

Run `python3 -B -m unittest discover -s ci`, ShellCheck on the shell sources
and actionlint on all workflows. These are control and syntax checks. Boot
evidence comes only from the VM job. See [NOTICE](NOTICE), [GPLv3](LICENSE)
and [Apache-2.0](LICENSE.Apache-2.0) for attribution and terms.

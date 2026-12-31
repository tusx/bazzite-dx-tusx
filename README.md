# Bazzite DX TUSX

A single x86-64 KDE bootable OCI derivative of [Bazzite DX](https://github.com/ublue-os/bazzite).
**Experimental. No boot-tested release is claimed by this source tree.**
Use only a promoted digest with verifiable release evidence.

## Package inventory

**TUSX adds six Fedora RPMs and one prebuilt tool to Bazzite DX.** The
[full inherited RPM list](#full-inherited-rpm-inventory) below covers 2,778
package builds. The inspected TUSX image has 2,784 RPMs. No inherited RPM
was removed, upgraded, downgraded or replaced. Mergerfs is outside the RPM
database. TUSX compiles no software from GitHub source.

### Added by TUSX

In the published image, DNF5 recorded all six installs from Fedora 45
`updates`. The first three were explicit requests. The other three were
dependencies. Versions include the RPM epoch, release and architecture.

| Package | Why installed | Version | Purpose |
| --- | --- | --- | --- |
| [`nodejs`](https://packages.fedoraproject.org/pkgs/nodejs22/nodejs/) | Requested | `1:22.23.4-5.fc45.x86_64` | Select the default Node.js runtime |
| [`nodejs-npm`](https://packages.fedoraproject.org/pkgs/nodejs22/nodejs-npm/) | Requested | `2:10.9.9-1.22.23.4.5.fc45.x86_64` | Select the matching npm package |
| [`syncthing`](https://packages.fedoraproject.org/pkgs/syncthing/syncthing/) | Requested | `0:2.2.0-1.fc45.x86_64` | Synchronize files between devices |
| [`nodejs22`](https://packages.fedoraproject.org/pkgs/nodejs22/nodejs22/) | Dependency | `1:22.23.4-5.fc45.x86_64` | Node.js 22 runtime |
| [`nodejs22-libs`](https://packages.fedoraproject.org/pkgs/nodejs22/nodejs22-libs/) | Dependency | `1:22.23.4-5.fc45.x86_64` | Node.js and V8 libraries |
| [`nodejs22-npm`](https://packages.fedoraproject.org/pkgs/nodejs22/nodejs22-npm/) | Dependency | `2:10.9.9-1.22.23.4.5.fc45.noarch` | npm implementation for Node.js 22 |

**GitHub release binary.** [mergerfs 2.42.0](https://github.com/trapexit/mergerfs/releases/tag/2.42.0)
pools directories in a single filesystem. The [installer](build_files/build.sh)
extracts the static Linux amd64 executable and `mount.mergerfs` from the
release archive and creates the `fsck.mergerfs` symlink. It includes the
upstream license and leaves out the setuid helper. Both executable files
match the pinned archive. The [lock](build_files/inputs.lock.json) records
the SHA-256 of the archive, license and every RPM.

**What can vary.** The [published recipe](https://github.com/tusx/bazzite-dx-tusx/blob/6e4aa1e763d246b7a93e3e2a71819d32c8a6eef9e8581ae229452be1649c64cd/build_files/build.sh)
predates package snapshots. Its six versions match the main lock at the
time of this inventory. Current [resolution and installation](build_files/inputs.py)
use Fedora `fedora` and `updates` for discovery, disable weak dependencies,
verify signatures and hashes, then install only the selected local RPMs
offline. An unexpected RPM change fails the build. [Release snapshots](RELEASES.md)
can change versions, hold back a group or omit it for safety. On newer
images inspect `/usr/share/bazzite-dx-tusx/inputs.lock.json` for that build.

### Supplied by Bazzite DX

These examples are already in the base. [TUSX checks](build_files/check.sh)
verify required packages, tools, drivers and firmware without installing
another desktop, kernel or driver stack.

| Area | Inherited examples |
| --- | --- |
| Desktop and hardware | `plasma-desktop`, `kde-connect`, `kdeconnectd`, `NetworkManager-wifi`, `kernel-core`, `amd-gpu-firmware`, `mesa-vulkan-drivers`, `fwupd` |
| System and recovery | `bootc`, `rpm-ostree`, `uupd`, `nfs-utils`, `openssh-clients`, `rsync`, `python3`, `tar`, `zstd`, `util-linux`, `btop`, `fastfetch` |
| Development and containers | `code`, `git-core`, `gcc`, `flatpak`, `flatpak-builder`, `docker-ce`, `podman` with Quadlet, `distrobox`, `toolbox` |
| Virtualization and gaming | `qemu-kvm`, `libvirt`, `virt-manager`, `edk2-ovmf`, `waydroid`, `steam`, `lutris` |

The [DX install script](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/build_files/bazzite-dx/01-install-packages.sh)
enables Microsoft's VS Code repository for `code`, Docker's repository
for `containerd.io`, `docker-buildx-plugin`, `docker-ce`, `docker-ce-cli`
and `docker-compose-plugin`, and Universal Blue's packages Copr for
`ublue-setup-services`. Bazzite also [configures other repositories](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/build_files/bazzite/04-initialize.sh).
Its [cleanup step](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/build_files/cleanup.sh)
clears DNF history. The appendix therefore groups inherited RPMs by recorded
vendor. Exact download repositories and install reasons are unavailable
for many inherited packages.

<details>
<summary>Inherited GitHub downloads, optional software and build tools</summary>

- **GitHub downloads in the upstream recipe.** Bazzite fetches
  [extest libraries and a Sunshine setup script](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/build_files/bazzite/07-install-packages.sh#L138-L162),
  the [Winetricks script](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/build_files/bazzite/08-install-steam-lutris.sh#L69-L80)
  and a [prebuilt ujust-picker](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/build_files/bazzite/09-install-ujust-picker.sh).
  It also downloads [DXVK and Distrobox examples, a Waydroid GPU selector and bash-preexec](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/build_files/bazzite/12-finalize.sh#L187-L225).
  These are upstream binaries, scripts or configuration files. The RPM
  database cannot establish every bundled file's version.
- **Installer and first login.** The [upstream KDE installer list](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/installer/kde_flatpaks/flatpaks)
  includes Flatpaks such as Firefox, Okular and Flatseal. The [DX user setup hook](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/system_files/dx/usr/share/ublue-os/user-setup.hooks.d/11-vscode-extensions.sh)
  requests VS Code Dev Containers, Remote SSH and Container Tools. Optional
  [DX Homebrew recipes](https://github.com/ublue-os/bazzite/blob/7f9bea07279444adb1d084a949a4a88a8711dbc2/system_files/dx/usr/share/ublue-os/just/95-bazzite-dx.just)
  offer fonts and AI tools. TUSX adds no first-boot installer, Flatpak,
  Homebrew formula or npm application. Actual user installations vary.
- **Build and test only.** The [build context](ci/context.sh) stages scripts,
  notices, the lock and downloads for the [Containerfile](Containerfile).
  The [runner](ci/capacity.sh) installs Ubuntu `acl`, `qemu-system-x86`,
  `ovmf-generic` and `python3-virt-firmware` for VM testing. [CI setup](ci/setup.sh)
  downloads its own Cosign binary. These runner copies stay out of the
  image. DX supplies its own virtualization tools and `cosign` RPM.

</details>

Avoid running two Syncthing instances on the same folders. TUSX configures
no drives, exports, accounts, login sessions, networks or fan policies.
Keep device settings outside this repository. Image checks do not certify
physical hardware or user applications.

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

## Full inherited RPM inventory

This snapshot covers the following two immutable OCI manifests. A moving
`stable` tag may point elsewhere later.

| Image | Manifest digest |
| --- | --- |
| [Bazzite DX 45.20261221](https://github.com/ublue-os/bazzite/tree/7f9bea07279444adb1d084a949a4a88a8711dbc2) · `ghcr.io/ublue-os/bazzite-dx` | `sha256:f70cbb04cdf69389063ef492c1cacfc8cfab58e01b7c4b0658bdf1a10c203284` |
| [TUSX build 6e4aa1e](https://github.com/tusx/bazzite-dx-tusx/tree/6e4aa1e763d246b7a93e3e2a71819d32c8a6eef9e8581ae229452be1649c64cd) · `ghcr.io/tusx/bazzite-dx-tusx` | `sha256:fb57a15f5171ad150e90f22a2fefd46ae34c7c453e79c9c5601f5872ff906938` |

The TUSX image retains all 256 uncompressed DX layer IDs and adds one layer.
Comparison of the two RPM databases found **2,778 inherited builds across
2,551 package names**. The 1,943 x86_64, 608 noarch and 227 i686 builds
include multilib dependencies. All inherited RPM headers matched. The
[custom additions](#added-by-tusx) bring the count to **2,784 builds across
2,557 names**. Both counts exclude 12 `gpg-pubkey` records. The
inventory covers RPM packages. It excludes individual files outside RPM.

Each line shows `name | epoch:version-release | architecture`. Vendor groups
come from RPM headers and do not prove which mirror served a package.
On an unmodified deployment of either digest, reproduce the checksum
of the sorted `name-epoch:version-release.architecture` entries with this
read-only command.

```sh
rpm -qa --qf '%{NAME}-%{EPOCHNUM}:%{VERSION}-%{RELEASE}.%{ARCH}\n' |
  grep -v '^gpg-pubkey-' | LC_ALL=C sort | sha256sum
```

- DX RPM list — `c2e8565ad0fa81fb8e199a04fae1a0562d4443dc614d3d644d9285277237b30a`
- TUSX RPM list — `95320a912519b203a4ee14c212a9c55e9217b7432f49263b24fe91ac7cc07c26`

Remove the final `| sha256sum` to inspect the entries. Layered packages
or a different digest can change the result. Use [signature and provenance
verification](#signed-deployment-and-rollback) to establish image trust.

<details>
<summary>Fedora Project · 0–C (225)</summary>

```text
7zip                         | 0:26.06-1.fc45 | x86_64
7zip-standalone              | 0:26.06-1.fc45 | x86_64
aardvark-dns                 | 2:2.1.0-1.fc45 | x86_64
abattis-cantarell-fonts      | 0:0.301-18.fc45 | noarch
abattis-cantarell-vf-fonts   | 0:0.301-18.fc45 | noarch
abseil-cpp                   | 0:20260526.0-3.fc45 | i686
abseil-cpp                   | 0:20260526.0-3.fc45 | x86_64
accounts-qml-module-qt6      | 0:0.7^20231216.05e79eb-9.fc45 | x86_64
accountsservice              | 0:26.27.3-2.fc45 | x86_64
accountsservice-libs         | 0:26.27.3-2.fc45 | x86_64
acl                          | 0:2.4.0-2.fc45 | x86_64
acpica-tools                 | 0:20260930-1.fc45 | x86_64
acpid                        | 0:2.0.34-18.fc45 | x86_64
adobe-mappings-cmap          | 0:20231115-6.fc45 | noarch
adobe-mappings-cmap-deprecated | 0:20231115-6.fc45 | noarch
adobe-mappings-pdf           | 0:20190401-13.fc45 | noarch
adwaita-cursor-theme         | 0:51.0-1.fc45 | noarch
adwaita-icon-theme           | 0:51.0-1.fc45 | noarch
adwaita-icon-theme-legacy    | 0:46.2-12.fc45 | noarch
adwaita-mono-fonts           | 0:51.0-1.fc45 | noarch
adwaita-sans-fonts           | 0:51.0-1.fc45 | noarch
aha                          | 0:0.5.1-17.fc45 | x86_64
akonadi-server               | 0:26.12.0-1.fc45 | x86_64
akonadi-server-mysql         | 0:26.12.0-1.fc45 | x86_64
alsa-firmware                | 0:1.2.4-18.fc45 | noarch
alsa-lib                     | 0:1.2.16.1-2.fc45 | i686
alsa-lib                     | 0:1.2.16.1-2.fc45 | x86_64
alsa-plugins-a52             | 0:1.2.12-11.fc45 | x86_64
alsa-sof-firmware            | 0:2026.09.2-1.fc45 | noarch
alsa-tools-firmware          | 0:1.2.15-5.fc45 | x86_64
alsa-ucm                     | 0:1.2.16.1-2.fc45 | noarch
alsa-utils                   | 0:1.2.16-2.fc45 | x86_64
alternatives                 | 0:1.33-6.fc45 | x86_64
amd-gpu-firmware             | 0:20261124-1.fc45 | noarch
amd-ucode-firmware           | 0:20261124-1.fc45 | noarch
amdsmi                       | 0:7.2.1-8.fc45 | x86_64
android-tools                | 1:37.0.1-1.fc45 | x86_64
anthy-unicode                | 0:1.0.0.20260213-3.fc45 | x86_64
antiword                     | 0:0.38.2-2.fc45 | x86_64
appstream                    | 0:1.1.3-4.fc45 | x86_64
appstream-compose            | 0:1.1.3-4.fc45 | x86_64
appstream-qt                 | 0:1.1.3-4.fc45 | x86_64
apr                          | 0:1.7.6-6.fc45 | x86_64
apr-util                     | 0:1.6.5-2.fc45 | x86_64
apr-util-lmdb                | 0:1.6.5-2.fc45 | x86_64
apr-util-openssl             | 0:1.6.5-2.fc45 | x86_64
aribb24                      | 0:1.0.3^20160216git5e9be27-6.fc45 | i686
aribb24                      | 0:1.0.3^20160216git5e9be27-6.fc45 | x86_64
ark                          | 0:26.12.0-1.fc45 | x86_64
ark-libs                     | 0:26.12.0-1.fc45 | x86_64
assimp                       | 0:6.0.6-1.fc45 | x86_64
at-spi2-atk                  | 0:2.62.2-1.fc45 | i686
at-spi2-atk                  | 0:2.62.2-1.fc45 | x86_64
at-spi2-core                 | 0:2.62.2-1.fc45 | i686
at-spi2-core                 | 0:2.62.2-1.fc45 | x86_64
atheros-firmware             | 0:20261124-1.fc45 | noarch
atk                          | 0:2.62.2-1.fc45 | i686
atk                          | 0:2.62.2-1.fc45 | x86_64
attr                         | 0:2.6.0-2.fc45 | x86_64
audiocd-kio                  | 0:26.12.0-1.fc45 | x86_64
audiocd-kio-doc              | 0:26.12.0-1.fc45 | noarch
audit                        | 0:4.2.2-2.fc45 | x86_64
audit-libs                   | 0:4.2.2-2.fc45 | x86_64
audit-rules                  | 0:4.2.2-2.fc45 | x86_64
augeas-libs                  | 0:1.14.2-0.13.20260408gitada6219.fc45 | x86_64
aurorae                      | 0:6.8.4-2.fc45 | x86_64
authselect                   | 0:1.8.0-1.fc45 | x86_64
authselect-libs              | 0:1.8.0-1.fc45 | x86_64
avahi                        | 0:0.9~rc2-9.fc45 | x86_64
avahi-glib                   | 0:0.9~rc2-9.fc45 | i686
avahi-glib                   | 0:0.9~rc2-9.fc45 | x86_64
avahi-gobject                | 0:0.9~rc2-9.fc45 | x86_64
avahi-libs                   | 0:0.9~rc2-9.fc45 | i686
avahi-libs                   | 0:0.9~rc2-9.fc45 | x86_64
avahi-tools                  | 0:0.9~rc2-9.fc45 | x86_64
b43-fwcutter                 | 0:021-1.fc45 | x86_64
b43-openfwwf                 | 0:5.2-49.fc45 | noarch
baloo-widgets                | 0:26.12.0-1.fc45 | x86_64
bash                         | 0:5.3.15-2.fc45 | x86_64
bash-color-prompt            | 0:0.7.1-4.fc45 | noarch
bash-completion              | 1:2.18-1.fc45 | noarch
bc                           | 0:1.08.2-5.fc45 | x86_64
bcc                          | 0:0.36.1-3.fc45 | x86_64
bind-libs                    | 32:9.18.51^git20261102.973d8646-43.fc45 | x86_64
bind-utils                   | 32:9.18.51^git20261102.973d8646-43.fc45 | x86_64
binutils                     | 0:2.47-1.fc45 | x86_64
bison                        | 0:3.8.2-16.fc45 | x86_64
blake3                       | 0:1.8.6-1.fc45 | x86_64
bluedevil                    | 0:6.8.4-2.fc45 | x86_64
bolt                         | 0:0.9.11-2.fc45 | x86_64
boost                        | 0:1.90.0-13.fc45 | x86_64
boost-atomic                 | 0:1.90.0-13.fc45 | x86_64
boost-charconv               | 0:1.90.0-13.fc45 | x86_64
boost-chrono                 | 0:1.90.0-13.fc45 | x86_64
boost-cobalt                 | 0:1.90.0-13.fc45 | x86_64
boost-container              | 0:1.90.0-13.fc45 | x86_64
boost-context                | 0:1.90.0-13.fc45 | x86_64
boost-contract               | 0:1.90.0-13.fc45 | x86_64
boost-coroutine              | 0:1.90.0-13.fc45 | x86_64
boost-date-time              | 0:1.90.0-13.fc45 | x86_64
boost-fiber                  | 0:1.90.0-13.fc45 | x86_64
boost-filesystem             | 0:1.90.0-13.fc45 | x86_64
boost-graph                  | 0:1.90.0-13.fc45 | x86_64
boost-iostreams              | 0:1.90.0-13.fc45 | x86_64
boost-json                   | 0:1.90.0-13.fc45 | x86_64
boost-locale                 | 0:1.90.0-13.fc45 | x86_64
boost-log                    | 0:1.90.0-13.fc45 | x86_64
boost-math                   | 0:1.90.0-13.fc45 | x86_64
boost-nowide                 | 0:1.90.0-13.fc45 | x86_64
boost-process                | 0:1.90.0-13.fc45 | x86_64
boost-program-options        | 0:1.90.0-13.fc45 | x86_64
boost-python3                | 0:1.90.0-13.fc45 | x86_64
boost-random                 | 0:1.90.0-13.fc45 | x86_64
boost-regex                  | 0:1.90.0-13.fc45 | x86_64
boost-serialization          | 0:1.90.0-13.fc45 | x86_64
boost-stacktrace             | 0:1.90.0-13.fc45 | x86_64
boost-test                   | 0:1.90.0-13.fc45 | x86_64
boost-thread                 | 0:1.90.0-13.fc45 | x86_64
boost-timer                  | 0:1.90.0-13.fc45 | x86_64
boost-type_erasure           | 0:1.90.0-13.fc45 | x86_64
boost-url                    | 0:1.90.0-13.fc45 | x86_64
boost-wave                   | 0:1.90.0-13.fc45 | x86_64
bootc                        | 0:1.17.1-1.fc45 | x86_64
bootupd                      | 0:0.3.2-1.fc45 | x86_64
bpftop                       | 0:0.9.1-1.fc45 | x86_64
bpftrace                     | 0:0.26.1-2.fc45 | x86_64
braille-printer-app          | 1:2.0~b0^386eea385f-12.fc45 | x86_64
brcmfmac-firmware            | 0:20261124-1.fc45 | noarch
breeze-cursor-theme          | 0:6.8.4-1.fc45 | noarch
breeze-gtk-common            | 0:6.8.4-1.fc45 | noarch
breeze-gtk-gtk3              | 0:6.8.4-1.fc45 | noarch
breeze-gtk-gtk4              | 0:6.8.4-1.fc45 | noarch
breeze-icon-theme            | 0:6.33.0-1.fc45 | noarch
brlapi                       | 0:0.8.8-9.fc45 | x86_64
brltty                       | 0:6.9.1-9.fc45 | x86_64
btop                         | 0:1.4.7-2.fc45 | x86_64
btrfs-assistant              | 0:2.2-7.fc45 | x86_64
btrfs-progs                  | 0:7.1-1.fc45 | x86_64
btrfsmaintenance             | 0:0.5.2-7.fc45 | noarch
bubblewrap                   | 0:0.13.1-1.fc45 | x86_64
buildah                      | 2:1.46.1-1.fc45 | x86_64
bzip2                        | 0:1.0.8-24.fc45 | x86_64
bzip2-libs                   | 0:1.0.8-24.fc45 | i686
bzip2-libs                   | 0:1.0.8-24.fc45 | x86_64
c-ares                       | 0:1.34.9-1.fc45 | x86_64
c2esp                        | 0:2.7-39.fc45 | x86_64
ca-certificates              | 0:2026.2.94_v10.0.405-1.fc45 | noarch
cabextract                   | 0:1.11-11.fc45 | x86_64
cage                         | 0:0.3.1-2.fc45 | x86_64
cairo                        | 0:1.18.6-1.fc45 | i686
cairo                        | 0:1.18.6-1.fc45 | x86_64
cairo-gobject                | 0:1.18.6-1.fc45 | i686
cairo-gobject                | 0:1.18.6-1.fc45 | x86_64
cairomm1.16                  | 0:1.18.1-1.fc45 | x86_64
capstone                     | 0:5.0.6-6.fc45 | x86_64
catatonit                    | 0:0.2.1-6.fc45 | x86_64
catdoc                       | 0:0.95-31.fc45 | x86_64
ccache                       | 0:4.13.6-3.fc45 | x86_64
cdparanoia-libs              | 0:10.2-51.fc45 | x86_64
checkpolicy                  | 0:3.11-2.fc45 | x86_64
chrony                       | 0:4.9-1.fc45 | x86_64
cifs-utils                   | 0:7.9-2.fc45 | x86_64
cifs-utils-info              | 0:7.9-2.fc45 | x86_64
cirrus-audio-firmware        | 0:20261124-1.fc45 | noarch
cjson                        | 0:1.7.19-2.fc45 | x86_64
clang22-libs                 | 0:22.1.8-2.fc45 | x86_64
clang22-resource-filesystem  | 0:22.1.8-2.fc45 | x86_64
cldr-emoji-annotation        | 1:49-1.fc45 | noarch
cldr-emoji-annotation-dtd    | 1:49-1.fc45 | noarch
clevis                       | 0:25-1.fc45 | x86_64
clevis-luks                  | 0:25-1.fc45 | x86_64
clevis-pin-tpm2              | 0:0.5.5-2.fc45 | x86_64
clinfo                       | 0:3.1.26.09.26-1.fc45 | x86_64
cmake-filesystem             | 0:4.3.0-7.fc45 | x86_64
cockpit-bridge               | 0:375-1.fc45 | noarch
cockpit-files                | 0:49-1.fc45 | noarch
cockpit-networkmanager       | 0:375-1.fc45 | noarch
cockpit-podman               | 0:134-1.fc45 | noarch
cockpit-storaged             | 0:375-1.fc45 | noarch
cockpit-system               | 0:375-1.fc45 | noarch
codec2                       | 0:1.2.0-10.fc45 | i686
codec2                       | 0:1.2.0-10.fc45 | x86_64
color-filesystem             | 0:1-39.fc45 | noarch
colord                       | 0:1.4.8-5.fc45 | x86_64
colord-kde                   | 0:26.12.0-1.fc45 | x86_64
colord-libs                  | 0:1.4.8-5.fc45 | i686
colord-libs                  | 0:1.4.8-5.fc45 | x86_64
composefs                    | 0:1.0.8-7.fc45 | x86_64
composefs-libs               | 0:1.0.8-7.fc45 | x86_64
compsize                     | 0:1.5^git20250123.d79eacf-16.fc45 | x86_64
conmon                       | 2:2.2.1-2.fc45 | x86_64
container-selinux            | 4:2.251.0-1.fc45 | noarch
containers-common            | 5:0.70.0-1.fc45 | noarch
containers-common-extra      | 5:0.70.0-1.fc45 | noarch
coreutils                    | 0:9.11-6.fc45 | x86_64
coreutils-common             | 0:9.11-6.fc45 | x86_64
corosynclib                  | 0:3.2.0-1.fc45 | x86_64
cpio                         | 0:2.15-10.fc45 | x86_64
cpp                          | 0:16.2.1-3.fc45 | x86_64
cpuinfo                      | 0:25.11.14-1.gitf858c30.fc45.1 | x86_64
cracklib                     | 0:2.10.3-2.fc45 | x86_64
cracklib-dicts               | 0:2.10.3-2.fc45 | x86_64
criu                         | 0:4.3.1-1.fc45 | x86_64
criu-libs                    | 0:4.3.1-1.fc45 | x86_64
crun                         | 0:1.31-1.fc45 | x86_64
crypto-policies              | 0:20260713-2.gitc42da77.fc45 | noarch
crypto-policies-scripts      | 0:20260713-2.gitc42da77.fc45 | noarch
cryptsetup                   | 0:2.8.9-1.fc45 | x86_64
cryptsetup-libs              | 0:2.8.9-1.fc45 | x86_64
ctags                        | 0:6.2.1-5.fc45 | x86_64
cups                         | 1:2.4.21-3.fc45 | x86_64
cups-browsed                 | 1:2.1.1-9.fc45 | x86_64
cups-client                  | 1:2.4.21-3.fc45 | x86_64
cups-filesystem              | 1:2.4.21-3.fc45 | noarch
cups-filters                 | 1:2.0.1-18.fc45 | x86_64
cups-filters-driverless      | 1:2.0.1-18.fc45 | x86_64
cups-ipptool                 | 1:2.4.21-3.fc45 | x86_64
cups-libs                    | 1:2.4.21-3.fc45 | i686
cups-libs                    | 1:2.4.21-3.fc45 | x86_64
curl                         | 0:8.21.0-13.fc45 | x86_64
cxx-rust-cssparser           | 0:1.1.0-1.fc45 | x86_64
cyrus-sasl-gssapi            | 0:2.1.28-37.fc45 | x86_64
cyrus-sasl-lib               | 0:2.1.28-37.fc45 | i686
cyrus-sasl-lib               | 0:2.1.28-37.fc45 | x86_64
cyrus-sasl-plain             | 0:2.1.28-37.fc45 | x86_64
```

</details>

<details>
<summary>Fedora Project · D–G (411)</summary>

```text
daxctl-libs                  | 0:86-1.fc45 | x86_64
dbus                         | 1:1.16.6-1.fc45 | x86_64
dbus-broker                  | 0:37-9.fc45 | x86_64
dbus-common                  | 1:1.16.6-1.fc45 | noarch
dbus-daemon                  | 1:1.16.6-1.fc45 | x86_64
dbus-libs                    | 1:1.16.6-1.fc45 | i686
dbus-libs                    | 1:1.16.6-1.fc45 | x86_64
dbus-tools                   | 1:1.16.6-1.fc45 | x86_64
dbus-x11                     | 1:1.16.6-1.fc45 | x86_64
dconf                        | 0:51.0-1.fc45 | x86_64
ddcutil                      | 0:3.0.2-1.fc45 | x86_64
debugedit                    | 0:5.4-1.fc45 | x86_64
default-editor               | 0:9.2-1.fc45 | noarch
default-fonts-am             | 0:4.3-3.fc45 | noarch
default-fonts-ar             | 0:4.3-3.fc45 | noarch
default-fonts-as             | 0:4.3-3.fc45 | noarch
default-fonts-ast            | 0:4.3-3.fc45 | noarch
default-fonts-be             | 0:4.3-3.fc45 | noarch
default-fonts-bg             | 0:4.3-3.fc45 | noarch
default-fonts-bn             | 0:4.3-3.fc45 | noarch
default-fonts-bo             | 0:4.3-3.fc45 | noarch
default-fonts-br             | 0:4.3-3.fc45 | noarch
default-fonts-chr            | 0:4.3-3.fc45 | noarch
default-fonts-cjk-mono       | 0:4.3-3.fc45 | noarch
default-fonts-cjk-sans       | 0:4.3-3.fc45 | noarch
default-fonts-cjk-serif      | 0:4.3-3.fc45 | noarch
default-fonts-core-emoji     | 0:4.3-3.fc45 | noarch
default-fonts-core-math      | 0:4.3-3.fc45 | noarch
default-fonts-core-mono      | 0:4.3-3.fc45 | noarch
default-fonts-core-sans      | 0:4.3-3.fc45 | noarch
default-fonts-core-serif     | 0:4.3-3.fc45 | noarch
default-fonts-dv             | 0:4.3-3.fc45 | noarch
default-fonts-dz             | 0:4.3-3.fc45 | noarch
default-fonts-el             | 0:4.3-3.fc45 | noarch
default-fonts-eo             | 0:4.3-3.fc45 | noarch
default-fonts-eu             | 0:4.3-3.fc45 | noarch
default-fonts-fa             | 0:4.3-3.fc45 | noarch
default-fonts-got            | 0:4.3-3.fc45 | noarch
default-fonts-gu             | 0:4.3-3.fc45 | noarch
default-fonts-he             | 0:4.3-3.fc45 | noarch
default-fonts-hi             | 0:4.3-3.fc45 | noarch
default-fonts-hy             | 0:4.3-3.fc45 | noarch
default-fonts-ia             | 0:4.3-3.fc45 | noarch
default-fonts-ii             | 0:4.3-3.fc45 | noarch
default-fonts-iu             | 0:4.3-3.fc45 | noarch
default-fonts-ka             | 0:4.3-3.fc45 | noarch
default-fonts-kab            | 0:4.3-3.fc45 | noarch
default-fonts-km             | 0:4.3-3.fc45 | noarch
default-fonts-kn             | 0:4.3-3.fc45 | noarch
default-fonts-ku             | 0:4.3-3.fc45 | noarch
default-fonts-lo             | 0:4.3-3.fc45 | noarch
default-fonts-mai            | 0:4.3-3.fc45 | noarch
default-fonts-ml             | 0:4.3-3.fc45 | noarch
default-fonts-mni            | 0:4.3-3.fc45 | noarch
default-fonts-mr             | 0:4.3-3.fc45 | noarch
default-fonts-my             | 0:4.3-3.fc45 | noarch
default-fonts-nb             | 0:4.3-3.fc45 | noarch
default-fonts-ne             | 0:4.3-3.fc45 | noarch
default-fonts-nn             | 0:4.3-3.fc45 | noarch
default-fonts-nqo            | 0:4.3-3.fc45 | noarch
default-fonts-nr             | 0:4.3-3.fc45 | noarch
default-fonts-nso            | 0:4.3-3.fc45 | noarch
default-fonts-or             | 0:4.3-3.fc45 | noarch
default-fonts-other-mono     | 0:4.3-3.fc45 | noarch
default-fonts-other-sans     | 0:4.3-3.fc45 | noarch
default-fonts-other-serif    | 0:4.3-3.fc45 | noarch
default-fonts-pa             | 0:4.3-3.fc45 | noarch
default-fonts-ru             | 0:4.3-3.fc45 | noarch
default-fonts-sat            | 0:4.3-3.fc45 | noarch
default-fonts-si             | 0:4.3-3.fc45 | noarch
default-fonts-ss             | 0:4.3-3.fc45 | noarch
default-fonts-syr            | 0:4.3-3.fc45 | noarch
default-fonts-ta             | 0:4.3-3.fc45 | noarch
default-fonts-te             | 0:4.3-3.fc45 | noarch
default-fonts-th             | 0:4.3-3.fc45 | noarch
default-fonts-tn             | 0:4.3-3.fc45 | noarch
default-fonts-ts             | 0:4.3-3.fc45 | noarch
default-fonts-uk             | 0:4.3-3.fc45 | noarch
default-fonts-ur             | 0:4.3-3.fc45 | noarch
default-fonts-ve             | 0:4.3-3.fc45 | noarch
default-fonts-vi             | 0:4.3-3.fc45 | noarch
default-fonts-xh             | 0:4.3-3.fc45 | noarch
default-fonts-yi             | 0:4.3-3.fc45 | noarch
default-fonts-zu             | 0:4.3-3.fc45 | noarch
desktop-backgrounds-kde      | 0:45.0.0-3.fc45 | noarch
desktop-file-utils           | 0:0.28-8.fc45 | x86_64
device-mapper                | 0:1.02.217-2.fc45 | x86_64
device-mapper-event          | 0:1.02.217-2.fc45 | x86_64
device-mapper-event-libs     | 0:1.02.217-2.fc45 | x86_64
device-mapper-libs           | 0:1.02.217-2.fc45 | x86_64
device-mapper-multipath-libs | 0:0.14.3-2.fc45 | x86_64
device-mapper-persistent-data | 0:1.3.5-1.fc45 | x86_64
dhcpcd                       | 0:10.5.2-2.fc45 | x86_64
diffutils                    | 0:3.12-6.fc45 | x86_64
distrobox                    | 0:1.8.2.6-1.fc45 | noarch
dlm-lib                      | 0:4.3.0-9.fc45 | x86_64
dmidecode                    | 1:3.7-2.fc45 | x86_64
dnf5                         | 0:5.4.10.0-1.fc45 | x86_64
dnf5-plugins                 | 0:5.4.10.0-1.fc45 | x86_64
dns-root-data                | 0:2026260100-5.fc45 | noarch
dnsmasq                      | 0:2.93-4.fc45 | x86_64
docbook-dtds                 | 0:1.0-93.fc45 | noarch
docbook-style-xsl            | 0:1.79.2-29.fc45 | noarch
dolphin                      | 0:26.12.0-1.fc45 | x86_64
dolphin-libs                 | 0:26.12.0-1.fc45 | x86_64
dolphin-plugins              | 0:26.12.0-1.fc45 | x86_64
dosfstools                   | 0:4.2-19.fc45 | x86_64
dotconf                      | 0:1.4.1-8.fc45 | x86_64
double-conversion            | 0:3.4.0-4.fc45 | x86_64
dracut                       | 0:111-5.fc45 | x86_64
duf                          | 0:0.9.1-4.fc45 | x86_64
duktape                      | 0:2.7.0-12.fc45 | i686
duktape                      | 0:2.7.0-12.fc45 | x86_64
dwz                          | 0:0.17-3.fc45 | x86_64
dymo-cups-drivers            | 0:1.4.0.5-27.fc45 | x86_64
e2fsprogs                    | 0:1.47.4-2.fc45 | x86_64
e2fsprogs-libs               | 0:1.47.4-2.fc45 | x86_64
editorconfig-libs            | 0:0.12.11-2.fc45 | x86_64
edk2-aarch64                 | 0:20261117-3.fc45 | noarch
edk2-loongarch64             | 0:20261117-3.fc45 | noarch
edk2-ovmf                    | 0:20261117-3.fc45 | noarch
edk2-riscv64                 | 0:20261117-3.fc45 | noarch
efi-filesystem               | 0:6-9.fc45 | noarch
efibootmgr                   | 0:18-13.fc45 | x86_64
efivar-libs                  | 0:39-13.fc45 | x86_64
egl-utils                    | 0:9.0.0-12.fc45 | x86_64
elfutils                     | 0:0.197-1.fc45 | x86_64
elfutils-debuginfod-client   | 0:0.197-1.fc45 | x86_64
elfutils-libelf              | 0:0.197-1.fc45 | i686
elfutils-libelf              | 0:0.197-1.fc45 | x86_64
elfutils-libelf-devel        | 0:0.197-1.fc45 | x86_64
elfutils-libs                | 0:0.197-1.fc45 | x86_64
emacs-filesystem             | 1:30.2-3.fc45 | x86_64
embree                       | 0:4.5.0-1.fc45 | x86_64
enchant2                     | 0:2.8.22-1.fc45 | x86_64
espeak-ng                    | 0:1.52.0-4.fc45 | x86_64
ethtool                      | 2:7.2-1.fc45 | x86_64
evtest                       | 0:1.36-3.fc45 | x86_64
exfatprogs                   | 0:1.4.5-1.fc45 | x86_64
exiv2                        | 0:0.28.9-1.fc45 | x86_64
exiv2-libs                   | 0:0.28.9-1.fc45 | x86_64
expat                        | 0:2.11.0-1.fc45 | i686
expat                        | 0:2.11.0-1.fc45 | x86_64
f2fs-tools                   | 0:1.16.0-11.fc45 | x86_64
f3                           | 0:10.0-2.fc45 | x86_64
f45-backgrounds-base         | 0:45.0.4-1.fc45 | noarch
f45-backgrounds-kde          | 0:45.0.4-1.fc45 | noarch
faad2-libs                   | 1:2.11.4-1.fc45 | x86_64
fastfetch                    | 0:2.68.1-1.fc45 | x86_64
fatresize                    | 0:1.1.0-21.20221116gitab78c48.fc45 | x86_64
fedora-appstream-metadata    | 0:20261002-2.fc45 | noarch
fedora-gpg-keys              | 0:45-1 | noarch
fedora-packager-kerberos     | 0:1.1-13.fc45 | noarch
fedora-release-common        | 0:45-14 | noarch
fedora-release-identity-kinoite | 0:45-14 | noarch
fedora-release-kinoite       | 0:45-14 | noarch
fedora-release-ostree-desktop | 0:45-14 | noarch
fedora-repos                 | 0:45-1 | noarch
fedora-repos-archive         | 0:45-1 | noarch
ffmpegthumbs                 | 0:26.12.0-1.fc45 | x86_64
fftw-libs-double             | 0:3.3.10-18.fc45 | x86_64
fftw-libs-single             | 0:3.3.10-18.fc45 | i686
fftw-libs-single             | 0:3.3.10-18.fc45 | x86_64
file                         | 0:5.48-3.fc45 | x86_64
file-libs                    | 0:5.48-3.fc45 | x86_64
filelight                    | 1:26.12.0-1.fc45 | x86_64
filesystem                   | 0:3.18-59.fc45 | x86_64
findutils                    | 1:4.11.0-2.fc45 | x86_64
fips-provider                | 0:1.5.3-2.fc45 | x86_64
fira-code-fonts              | 0:6.2-13.fc45 | noarch
firewall-config              | 0:2.5.2-1.fc45 | noarch
firewalld                    | 0:2.5.2-1.fc45 | noarch
firewalld-filesystem         | 0:2.5.2-1.fc45 | noarch
fish                         | 0:4.9.3-2.fc45 | x86_64
flac-libs                    | 0:1.5.0-9.fc45 | i686
flac-libs                    | 0:1.5.0-9.fc45 | x86_64
flatpak                      | 0:1.19.0^really1.18.6-1.fc45 | x86_64
flatpak-builder              | 0:1.4.12-2.fc45 | x86_64
flatpak-kcm                  | 0:6.8.4-1.fc45 | x86_64
flatpak-libs                 | 0:1.19.0^really1.18.6-1.fc45 | x86_64
flatpak-selinux              | 0:1.19.0^really1.18.6-1.fc45 | noarch
flatpak-session-helper       | 0:1.19.0^really1.18.6-1.fc45 | x86_64
flatpak-spawn                | 0:1.0.6-7.fc45 | x86_64
flex                         | 0:2.6.4-25.fc45 | x86_64
flite                        | 0:2.2-14.fc45 | x86_64
fmt                          | 0:12.1.0-3.fc45 | i686
fmt                          | 0:12.1.0-3.fc45 | x86_64
fontconfig                   | 0:2.18.4-1.fc45 | i686
fontconfig                   | 0:2.18.4-1.fc45 | x86_64
fonts-filesystem             | 1:5.0.0-4.fc45 | noarch
fpaste                       | 0:0.5.0.0-6.fc45 | noarch
fprintd                      | 0:1.94.5-6.fc45 | x86_64
fprintd-pam                  | 0:1.94.5-6.fc45 | x86_64
freeglut                     | 0:3.8.0-3.fc45 | x86_64
freerdp                      | 2:3.34.2-1.fc45 | x86_64
freerdp-libs                 | 2:3.34.2-1.fc45 | x86_64
freetype                     | 0:2.14.3-3.fc45 | i686
freetype                     | 0:2.14.3-3.fc45 | x86_64
fribidi                      | 0:1.0.18-1.fc45 | i686
fribidi                      | 0:1.0.18-1.fc45 | x86_64
fstrm                        | 0:0.6.1-15.fc45 | x86_64
fuse                         | 0:2.9.9-26.fc45 | x86_64
fuse-common                  | 0:3.18.3-1.fc45 | x86_64
fuse-libs                    | 0:2.9.9-26.fc45 | x86_64
fuse-overlayfs               | 0:1.17-1.fc45 | x86_64
fuse-sshfs                   | 0:3.7.6-2.fc45 | x86_64
fuse3                        | 0:3.18.3-1.fc45 | x86_64
fuse3-libs                   | 0:3.18.3-1.fc45 | x86_64
fwupd                        | 0:2.1.10-1.fc45 | x86_64
fwupd-efi                    | 0:1.9-4.fc45 | x86_64
fwupd-plugin-modem-manager   | 0:2.1.10-1.fc45 | x86_64
fwupd-plugin-uefi-capsule-data | 0:2.1.10-1.fc45 | x86_64
fxload                       | 0:2008_10_13-35.fc45 | x86_64
fzf                          | 0:0.75.0-2.fc45 | x86_64
game-music-emu               | 0:0.6.5-2.fc45 | x86_64
gawk                         | 0:5.4.1-1.fc45 | x86_64
gawk-all-langpacks           | 0:5.4.1-1.fc45 | x86_64
gcc                          | 0:16.2.1-3.fc45 | x86_64
gcr                          | 0:4.4.1-1.fc45 | x86_64
gcr-libs                     | 0:4.4.1-1.fc45 | x86_64
gd                           | 0:2.3.3-22.fc45 | x86_64
gdb                          | 0:18.1-1.fc45 | x86_64
gdb-headless                 | 0:18.1-1.fc45 | x86_64
gdbm                         | 1:1.23-12.fc45 | x86_64
gdbm-libs                    | 1:1.23-12.fc45 | i686
gdbm-libs                    | 1:1.23-12.fc45 | x86_64
gdisk                        | 0:1.0.10-6.fc45 | x86_64
gdk-pixbuf2                  | 0:2.44.8-3.fc45 | i686
gdk-pixbuf2                  | 0:2.44.8-3.fc45 | x86_64
gdouros-symbola-fonts        | 0:10.24-20.fc45 | noarch
generic-logos                | 0:18.0.0-29.fc45 | noarch
geoclue2                     | 0:2.8.2-2.fc45 | x86_64
gettext                      | 0:1.0-6.fc45 | x86_64
gettext-envsubst             | 0:1.0-6.fc45 | x86_64
gettext-libs                 | 0:1.0-6.fc45 | x86_64
gettext-runtime              | 0:1.0-6.fc45 | x86_64
ghostscript                  | 0:10.07.1-5.fc45 | x86_64
ghostscript-tools-fontutils  | 0:10.07.1-5.fc45 | noarch
ghostscript-tools-printing   | 0:10.07.1-5.fc45 | noarch
giflib                       | 0:6.1.3-3.fc45 | x86_64
git-core                     | 0:2.56.1-1.fc45 | x86_64
git-core-doc                 | 0:2.56.1-1.fc45 | noarch
git-subtree                  | 0:2.56.1-1.fc45 | noarch
glfw                         | 1:3.4-8.fc45 | i686
glfw                         | 1:3.4-8.fc45 | x86_64
glib-networking              | 0:2.90.1-1.fc45 | i686
glib-networking              | 0:2.90.1-1.fc45 | x86_64
glib2                        | 0:2.90.2-1.fc45 | i686
glib2                        | 0:2.90.2-1.fc45 | x86_64
glibc                        | 0:2.44-3.fc45 | i686
glibc                        | 0:2.44-3.fc45 | x86_64
glibc-all-langpacks          | 0:2.44-3.fc45 | x86_64
glibc-common                 | 0:2.44-3.fc45 | x86_64
glibc-devel                  | 0:2.44-3.fc45 | x86_64
glibc-gconv-extra            | 0:2.44-3.fc45 | x86_64
glibmm2.68                   | 0:2.90.0-1.fc45 | x86_64
glow                         | 0:3.0.0-1.fc45 | x86_64
glusterfs                    | 0:11.2-12.fc45 | x86_64
glusterfs-cli                | 0:11.2-12.fc45 | x86_64
glusterfs-client-xlators     | 0:11.2-12.fc45 | x86_64
glusterfs-fuse               | 0:11.2-12.fc45 | x86_64
glx-utils                    | 0:9.0.0-12.fc45 | x86_64
glycin-gtk4-libs             | 0:2.2.6-1.fc45 | x86_64
glycin-libs                  | 0:2.2.6-1.fc45 | i686
glycin-libs                  | 0:2.2.6-1.fc45 | x86_64
glycin-loaders               | 0:2.2.6-1.fc45 | i686
glycin-loaders               | 0:2.2.6-1.fc45 | x86_64
gmp                          | 1:6.3.0-6.fc45 | i686
gmp                          | 1:6.3.0-6.fc45 | x86_64
gnome-desktop3               | 0:51.0-1.fc45 | x86_64
gnome-disk-utility           | 0:46.1-9.fc45 | x86_64
gnulib-l10n                  | 0:20241231-4.fc45 | noarch
gnupg2                       | 0:2.4.9-18.fc45 | x86_64
gnupg2-dirmngr               | 0:2.4.9-18.fc45 | x86_64
gnupg2-gpg-agent             | 0:2.4.9-18.fc45 | x86_64
gnupg2-gpgconf               | 0:2.4.9-18.fc45 | x86_64
gnupg2-keyboxd               | 0:2.4.9-18.fc45 | x86_64
gnupg2-scdaemon              | 0:2.4.9-18.fc45 | x86_64
gnupg2-verify                | 0:2.4.9-18.fc45 | x86_64
gnustep-base-libs            | 0:1.31.0-11.fc45 | x86_64
gnustep-filesystem           | 0:2.9.3-5.fc45 | x86_64
gnustep-make                 | 0:2.9.3-5.fc45 | x86_64
gnutls                       | 0:3.8.14-1.fc45 | i686
gnutls                       | 0:3.8.14-1.fc45 | x86_64
gnutls-dane                  | 0:3.8.14-1.fc45 | x86_64
gnutls-utils                 | 0:3.8.14-1.fc45 | x86_64
gobject-introspection        | 0:1.86.0-11.fc45 | x86_64
gocryptfs                    | 0:2.6.1-7.fc45 | x86_64
godot-runner                 | 0:4.7.1-1.fc45 | x86_64
google-droid-sans-fonts      | 0:20200215-25.fc45 | noarch
google-noto-color-emoji-fonts | 0:20260921-1.fc45 | noarch
google-noto-emoji-fonts      | 0:20260921-1.fc45 | noarch
google-noto-fonts-common     | 0:20260601-3.fc45 | noarch
google-noto-naskh-arabic-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-arabic-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-armenian-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-balinese-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-bengali-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-canadian-aboriginal-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-cherokee-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-cjk-fonts   | 1:2.004-12.fc45 | noarch
google-noto-sans-cjk-vf-fonts | 1:2.004-12.fc45 | noarch
google-noto-sans-devanagari-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-egyptian-hieroglyphs-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-ethiopic-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-fonts       | 0:20260601-3.fc45 | noarch
google-noto-sans-georgian-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-gothic-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-gujarati-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-gurmukhi-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-hebrew-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-javanese-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-kannada-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-khmer-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-lao-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-math-fonts  | 0:20260601-3.fc45 | noarch
google-noto-sans-meetei-mayek-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-mono-cjk-vf-fonts | 1:2.004-12.fc45 | noarch
google-noto-sans-mono-fonts  | 0:20260601-3.fc45 | noarch
google-noto-sans-mono-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-nko-fonts   | 0:20260601-3.fc45 | noarch
google-noto-sans-ol-chiki-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-oriya-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-sinhala-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-sundanese-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-symbols-2-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-symbols-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-syriac-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-tamil-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-telugu-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-thaana-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-thai-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-sans-vf-fonts    | 0:20260601-3.fc45 | noarch
google-noto-sans-yi-fonts    | 0:20260601-3.fc45 | noarch
google-noto-serif-armenian-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-bengali-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-cjk-vf-fonts | 1:2.003-5.fc45 | noarch
google-noto-serif-devanagari-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-ethiopic-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-fonts      | 0:20260601-3.fc45 | noarch
google-noto-serif-georgian-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-gujarati-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-gurmukhi-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-hebrew-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-kannada-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-khmer-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-lao-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-oriya-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-sinhala-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-tamil-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-telugu-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-thai-vf-fonts | 0:20260601-3.fc45 | noarch
google-noto-serif-vf-fonts   | 0:20260601-3.fc45 | noarch
gperftools-libs              | 0:2.18.1-2.fc45 | x86_64
gpgme                        | 0:2.3.1-1.fc45 | x86_64
gpgmepp                      | 1:2.0.0-2.fc45 | x86_64
gpm-libs                     | 0:1.20.7-54.fc45 | x86_64
gpsd-libs                    | 1:3.27.5-8.fc45 | x86_64
graphene                     | 0:1.10.8-6.fc45 | x86_64
graphite2                    | 0:1.3.14-22.fc45 | i686
graphite2                    | 0:1.3.14-22.fc45 | x86_64
greenboot                    | 0:0.16.7-0.fc45 | x86_64
greenboot-default-health-checks | 0:0.16.7-0.fc45 | x86_64
grep                         | 0:3.12-4.fc45 | x86_64
groff-base                   | 0:1.24.1-2.fc45 | x86_64
grub2-common                 | 1:2.12-84.fc45 | noarch
grub2-efi-ia32               | 1:2.12-84.fc45 | x86_64
grub2-efi-x64                | 1:2.12-84.fc45 | x86_64
grub2-pc                     | 1:2.12-84.fc45 | x86_64
grub2-pc-modules             | 1:2.12-84.fc45 | noarch
grub2-tools                  | 1:2.12-84.fc45 | x86_64
grub2-tools-extra            | 1:2.12-84.fc45 | x86_64
grub2-tools-minimal          | 1:2.12-84.fc45 | x86_64
gsettings-desktop-schemas    | 0:51.0-1.fc45 | x86_64
gsm                          | 0:1.0.24-3.fc45 | i686
gsm                          | 0:1.0.24-3.fc45 | x86_64
gspell                       | 0:1.14.6-1.fc45 | x86_64
gssdp                        | 0:1.6.6-3.fc45 | x86_64
gssproxy                     | 0:0.9.2-13.fc45 | x86_64
gstreamer1                   | 0:1.28.10-1.fc45 | x86_64
gstreamer1-plugin-dav1d      | 0:0.15.4-1.fc45 | x86_64
gstreamer1-plugin-libav      | 0:1.28.10-1.fc45 | x86_64
gstreamer1-plugins-bad-free  | 0:1.28.10-1.fc45 | x86_64
gstreamer1-plugins-bad-free-libs | 0:1.28.10-1.fc45 | x86_64
gstreamer1-plugins-base      | 0:1.28.10-1.fc45 | x86_64
gstreamer1-plugins-good      | 0:1.28.10-2.fc45 | x86_64
gstreamer1-plugins-good-qt6  | 0:1.28.10-2.fc45 | x86_64
gstreamer1-plugins-ugly-free | 0:1.28.10-1.fc45 | x86_64
gtk-layer-shell              | 0:0.10.1-2.fc45 | x86_64
gtk-update-icon-cache        | 0:3.24.52-7.fc45 | x86_64
gtk-vnc2                     | 0:1.5.0-6.fc45 | x86_64
gtk3                         | 0:3.24.52-7.fc45 | i686
gtk3                         | 0:3.24.52-7.fc45 | x86_64
gtk4                         | 0:4.24.2-2.fc45 | x86_64
gtkmm4.0                     | 0:4.24.0-1.fc45 | x86_64
gtksourceview3               | 0:3.24.11-19.fc45 | x86_64
gtksourceview4               | 0:4.8.4-13.fc45 | x86_64
gtksourceview5               | 0:5.22.0-2.fc45 | x86_64
guestfs-tools                | 0:1.57.7-1.fc45 | x86_64
gum                          | 0:2.0.2-1.fc45 | x86_64
gupnp                        | 0:1.6.10-4.fc45 | x86_64
gupnp-igd                    | 0:1.6.0-15.fc45 | x86_64
gutenprint                   | 0:5.3.5-10.fc45 | x86_64
gutenprint-cups              | 0:5.3.5-10.fc45 | x86_64
gutenprint-libs              | 0:5.3.5-10.fc45 | x86_64
gvfs                         | 0:1.62.0-4.fc45 | x86_64
gvfs-client                  | 0:1.62.0-4.fc45 | x86_64
gvisor-tap-vsock             | 6:0.9.1-1.fc45 | x86_64
gvisor-tap-vsock-gvforwarder | 6:0.9.1-1.fc45 | x86_64
gvnc                         | 0:1.5.0-6.fc45 | x86_64
gzip                         | 0:1.14-4.fc45 | x86_64
```

</details>

<details>
<summary>Fedora Project · H–K (286)</summary>

```text
harfbuzz                     | 0:15.0.0-2.fc45 | i686
harfbuzz                     | 0:15.0.0-2.fc45 | x86_64
harfbuzz-icu                 | 0:15.0.0-2.fc45 | x86_64
harfbuzz-raster              | 0:15.0.0-2.fc45 | x86_64
harfbuzz-vector              | 0:15.0.0-2.fc45 | x86_64
hdparm                       | 0:9.65-11.fc45 | x86_64
hexedit                      | 0:1.6-11.fc45 | x86_64
hfsplus-tools                | 0:540.1.linux3-38.fc45 | x86_64
hfsutils                     | 0:3.2.6-57.fc45 | x86_64
hicolor-icon-theme           | 0:0.18-6.fc45 | noarch
hid-replay                   | 0:0.7.1-27.fc45 | x86_64
hidapi                       | 0:0.15.0-4.fc45 | x86_64
highway                      | 0:1.3.0-3.fc45 | i686
highway                      | 0:1.3.0-3.fc45 | x86_64
hiredis                      | 0:1.2.0-10.fc45 | x86_64
hivex-libs                   | 0:1.3.24-23.fc45 | x86_64
hostname                     | 0:3.25-5.fc45 | x86_64
hplip                        | 0:3.26.6-3.fc45 | x86_64
hplip-common                 | 0:3.26.6-3.fc45 | x86_64
hplip-libs                   | 0:3.26.6-3.fc45 | x86_64
hunspell                     | 0:1.7.6-1.fc45 | x86_64
hunspell-en                  | 0:0.20260225-3.fc45 | noarch
hunspell-en-AU               | 0:0.20260225-3.fc45 | noarch
hunspell-en-CA               | 0:0.20260225-3.fc45 | noarch
hunspell-en-GB               | 0:0.20260225-3.fc45 | noarch
hunspell-en-US               | 0:0.20260225-3.fc45 | noarch
hunspell-filesystem          | 0:1.7.6-1.fc45 | x86_64
hwdata                       | 0:0.414-1.fc45 | noarch
hyperv-daemons               | 0:6.10-4.fc45 | x86_64
hyperv-daemons-license       | 0:6.10-4.fc45 | noarch
hypervfcopyd                 | 0:6.10-4.fc45 | x86_64
hypervkvpd                   | 0:6.10-4.fc45 | x86_64
hypervvssd                   | 0:6.10-4.fc45 | x86_64
hyphen                       | 0:2.8.10-1.fc45 | x86_64
i2c-tools                    | 0:4.4-7.fc45 | x86_64
ibus                         | 0:1.5.35-2.fc45 | x86_64
ibus-anthy                   | 0:1.5.18-4.fc45 | x86_64
ibus-anthy-python            | 0:1.5.18-4.fc45 | noarch
ibus-chewing                 | 0:2.2.0-1.fc45 | x86_64
ibus-gtk3                    | 0:1.5.35-2.fc45 | x86_64
ibus-gtk4                    | 0:1.5.35-2.fc45 | x86_64
ibus-hangul                  | 0:1.5.5-13.fc45 | x86_64
ibus-libpinyin               | 0:1.16.5-6.fc45 | x86_64
ibus-libs                    | 0:1.5.35-2.fc45 | x86_64
ibus-m17n                    | 0:1.4.42-1.fc45 | x86_64
ibus-panel                   | 0:1.5.35-2.fc45 | x86_64
ibus-pinyin                  | 0:1.5.1-10.fc45 | x86_64
ibus-setup                   | 0:1.5.35-2.fc45 | noarch
ibus-table                   | 0:1.19.1-1.fc45 | noarch
ibus-table-chinese           | 0:1.8.15-1.fc45 | noarch
ibus-table-chinese-cangjie   | 0:1.8.15-1.fc45 | noarch
ibus-table-chinese-quick     | 0:1.8.15-1.fc45 | noarch
ibus-typing-booster          | 0:2.31.6-1.fc45 | noarch
icoutils                     | 0:0.32.3-21.fc45 | x86_64
icu-tzdata                   | 0:2026f-1.fc45 | noarch
igvm-libs                    | 0:0.4.0-11.fc45 | x86_64
iio-sensor-proxy             | 0:3.9-3.fc45 | x86_64
ilbc                         | 0:3.0.4-21.fc45 | i686
ilbc                         | 0:3.0.4-21.fc45 | x86_64
ima-evm-utils-libs           | 0:1.7-1.fc45 | x86_64
ImageMagick                  | 1:7.1.2.38-2.fc45 | x86_64
ImageMagick-libs             | 1:7.1.2.38-2.fc45 | x86_64
imath                        | 0:3.1.12-9.fc45 | x86_64
inih                         | 0:62-3.fc45 | x86_64
inih-cpp                     | 0:62-3.fc45 | x86_64
initscripts-service          | 0:10.27-3.fc45 | noarch
input-remapper               | 0:2.2.1-2.fc45 | noarch
intel-audio-firmware         | 0:20261124-1.fc45 | noarch
intel-gpu-firmware           | 0:20261124-1.fc45 | noarch
intel-igc                    | 0:2.43.10-1.fc45 | x86_64
intel-igc-libs               | 0:2.43.10-1.fc45 | x86_64
intel-lpmd                   | 0:0.1.1-2.fc45 | x86_64
intel-npu-firmware           | 0:20261124-1.fc45 | noarch
intel-opencl                 | 0:26.44.40734.11-2.fc45 | x86_64
intel-opencl-clang           | 0:22.1.4-1.fc45 | x86_64
intel-vpl-gpu-rt             | 0:26.3.4-1.fc45 | x86_64
intel-vsc-firmware           | 0:20261124-1.fc45 | noarch
ipp-usb                      | 0:0.9.34-3.fc45 | x86_64
iproute                      | 0:7.0.0-2.fc45 | x86_64
iproute-tc                   | 0:7.0.0-2.fc45 | x86_64
ipset                        | 0:7.24-4.fc45 | x86_64
ipset-libs                   | 0:7.24-4.fc45 | x86_64
iptables-libs                | 0:1.8.13-3.fc45 | x86_64
iptables-nft                 | 0:1.8.13-3.fc45 | x86_64
iptstate                     | 0:2.3.0-2.fc45 | x86_64
iputils                      | 0:20250605-3.fc45 | x86_64
ipxe-roms-qemu               | 1:2.0.0^20260614git13a83f4-6.fc45 | noarch
iscsi-initiator-utils        | 0:6.2.1.12-1.fc45 | x86_64
iscsi-initiator-utils-iscsiuio | 0:6.2.1.12-1.fc45 | x86_64
isns-utils-libs              | 0:0.103-8.fc45 | x86_64
iso-codes                    | 0:4.20.1-4.fc45 | noarch
iw                           | 0:6.17-3.fc45 | x86_64
iwlbluetooth-firmware        | 0:20261124-1.fc45 | noarch
iwlegacy-firmware            | 0:20261124-1.fc45 | noarch
iwlwifi-dvm-firmware         | 0:20261124-1.fc45 | noarch
iwlwifi-mld-firmware         | 0:20261124-1.fc45 | noarch
iwlwifi-mvm-firmware         | 0:20261124-1.fc45 | noarch
jansson                      | 0:2.14-5.fc45 | x86_64
jasper-libs                  | 0:4.2.8-3.fc45 | x86_64
javascriptcoregtk4.1         | 0:2.54.5-1.fc45 | x86_64
javascriptcoregtk6.0         | 0:2.54.5-1.fc45 | x86_64
jbig2dec-libs                | 0:0.20-9.fc45 | x86_64
jbigkit-libs                 | 0:2.1-34.fc45 | i686
jbigkit-libs                 | 0:2.1-34.fc45 | x86_64
jfsutils                     | 0:1.1.15-33.fc45 | x86_64
jomolhari-fonts              | 0:0.003-46.fc45 | noarch
jose                         | 0:14-8.fc45 | x86_64
jq                           | 0:1.8.2-5.fc45 | x86_64
json-c                       | 0:0.18-9.fc45 | x86_64
json-glib                    | 0:1.10.8-11.fc45 | i686
json-glib                    | 0:1.10.8-11.fc45 | x86_64
jsoncpp                      | 0:1.9.6-3.fc44 | x86_64
Judy                         | 0:1.0.5-43.fc45 | x86_64
just                         | 0:1.59.0-1.fc45 | x86_64
jxrlib                       | 0:1.4.9-1.fc45 | x86_64
kaccounts-integration-qt6    | 0:26.12.0-1.fc45 | x86_64
kaccounts-providers          | 0:26.12.0-1.fc45 | x86_64
kactivitymanagerd            | 0:6.8.4-1.fc45 | x86_64
kamera                       | 0:26.12.0-1.fc45 | x86_64
kasumi-common                | 0:2.5-51.fc45 | noarch
kasumi-unicode               | 0:2.5-51.fc45 | x86_64
kate                         | 0:26.12.0-1.fc45 | x86_64
kate-krunner-plugin          | 0:6.8.4-2.fc45 | x86_64
kate-libs                    | 0:26.12.0-1.fc45 | x86_64
kate-plugins                 | 0:26.12.0-1.fc45 | x86_64
kbd                          | 0:2.10.0-3.fc45 | x86_64
kbd-legacy                   | 0:2.10.0-3.fc45 | noarch
kbd-misc                     | 0:2.10.0-3.fc45 | noarch
kcm-plasma-keyboard          | 1:6.8.4-2.fc45 | x86_64
kcm-plasmalogin              | 0:6.8.4-2.fc45 | x86_64
kde-cli-tools                | 0:6.8.4-2.fc45 | x86_64
kde-connect                  | 0:26.12.0-1.fc45 | x86_64
kde-connect-libs             | 0:26.12.0-1.fc45 | x86_64
kde-filesystem               | 0:5-8.fc45 | x86_64
kde-gtk-config               | 0:6.8.4-1.fc45 | x86_64
kde-inotify-survey           | 0:26.12.0-1.fc45 | x86_64
kde-settings                 | 0:44.0-1.fc45 | noarch
kde-settings-plasma          | 0:44.0-1.fc45 | noarch
kde-settings-pulseaudio      | 0:44.0-1.fc45 | noarch
kdebugsettings               | 0:26.12.0-1.fc45 | x86_64
kdeconnectd                  | 0:26.12.0-1.fc45 | x86_64
kdecoration                  | 0:6.8.4-1.fc45 | x86_64
kdegraphics-mobipocket       | 0:26.12.0-1.fc45 | x86_64
kdegraphics-thumbnailers     | 0:26.12.0-1.fc45 | x86_64
kdenetwork-filesharing       | 0:26.12.0-1.fc45 | x86_64
kdeplasma-addons             | 0:6.8.4-2.fc45 | x86_64
kdesu                        | 1:6.8.4-2.fc45 | x86_64
kdialog                      | 0:26.12.0-1.fc45 | x86_64
kdnssd                       | 0:26.12.0-1.fc45 | x86_64
kdsoap-ws-discovery-client   | 0:0.4.0-7.fc45 | x86_64
kdsoap6                      | 0:2.2.0-10.fc45 | x86_64
keditbookmarks               | 0:26.12.0-1.fc45 | x86_64
keditbookmarks-libs          | 0:26.12.0-1.fc45 | x86_64
kernel-headers               | 0:7.3.3-300.fc45 | x86_64
kernel-tools                 | 0:7.3.9-300.fc45 | x86_64
kernel-tools-libs            | 0:7.3.9-300.fc45 | x86_64
keyutils                     | 0:1.6.3-8.fc45 | x86_64
keyutils-libs                | 0:1.6.3-8.fc45 | i686
keyutils-libs                | 0:1.6.3-8.fc45 | x86_64
kf5-filesystem               | 0:5.116.0-7.fc45 | x86_64
kf6-attica                   | 0:6.33.0-1.fc45 | x86_64
kf6-baloo                    | 0:6.33.0-1.fc45 | x86_64
kf6-baloo-file               | 0:6.33.0-1.fc45 | x86_64
kf6-baloo-libs               | 0:6.33.0-1.fc45 | x86_64
kf6-bluez-qt                 | 0:6.33.0-2.fc45 | x86_64
kf6-breeze-icons             | 0:6.33.0-1.fc45 | x86_64
kf6-filesystem               | 0:6.33.0-1.fc45 | x86_64
kf6-frameworkintegration     | 0:6.33.0-1.fc45 | x86_64
kf6-frameworkintegration-libs | 0:6.33.0-1.fc45 | x86_64
kf6-karchive                 | 0:6.33.0-1.fc45 | x86_64
kf6-kauth                    | 0:6.33.0-1.fc45 | x86_64
kf6-kbookmarks               | 0:6.33.0-1.fc45 | x86_64
kf6-kcalendarcore            | 0:6.33.0-2.fc45 | x86_64
kf6-kcmutils                 | 0:6.33.0-2.fc45 | x86_64
kf6-kcodecs                  | 0:6.33.0-1.fc45 | x86_64
kf6-kcolorscheme             | 0:6.33.0-2.fc45 | x86_64
kf6-kcompletion              | 0:6.33.0-1.fc45 | x86_64
kf6-kconfig                  | 0:6.33.0-1.fc45 | x86_64
kf6-kconfigwidgets           | 0:6.33.0-2.fc45 | x86_64
kf6-kcontacts                | 0:6.33.0-1.fc45 | x86_64
kf6-kcoreaddons              | 0:6.33.0-2.fc45 | x86_64
kf6-kcrash                   | 0:6.33.0-1.fc45 | x86_64
kf6-kdbusaddons              | 0:6.33.0-2.fc45 | x86_64
kf6-kdeclarative             | 0:6.33.0-2.fc45 | x86_64
kf6-kded                     | 0:6.33.0-1.fc45 | x86_64
kf6-kdesu                    | 0:6.33.0-1.fc45 | x86_64
kf6-kdnssd                   | 0:6.33.0-1.fc45 | x86_64
kf6-kdoctools                | 0:6.33.0-1.fc45 | x86_64
kf6-kfilemetadata            | 0:6.33.0-1.fc45 | x86_64
kf6-kglobalaccel             | 0:6.33.0-2.fc45 | x86_64
kf6-kguiaddons               | 0:6.33.0-2.fc45 | x86_64
kf6-kholidays                | 0:6.33.0-1.fc45 | x86_64
kf6-ki18n                    | 0:6.33.0-1.fc45 | x86_64
kf6-kiconthemes              | 0:6.33.0-2.fc45 | x86_64
kf6-kidletime                | 0:6.33.0-1.fc45 | x86_64
kf6-kidletime-x11            | 0:6.33.0-1.fc45 | x86_64
kf6-kimageformats            | 0:6.33.0-1.fc45 | x86_64
kf6-kio-core                 | 0:6.33.0-2.fc45 | x86_64
kf6-kio-core-libs            | 0:6.33.0-2.fc45 | x86_64
kf6-kio-doc                  | 0:6.33.0-2.fc45 | noarch
kf6-kio-file-widgets         | 0:6.33.0-2.fc45 | x86_64
kf6-kio-gui                  | 0:6.33.0-2.fc45 | x86_64
kf6-kio-widgets              | 0:6.33.0-2.fc45 | x86_64
kf6-kio-widgets-libs         | 0:6.33.0-2.fc45 | x86_64
kf6-kirigami                 | 0:6.33.0-2.fc45 | x86_64
kf6-kirigami-addons          | 0:1.16.1-2.fc45 | x86_64
kf6-kitemmodels              | 0:6.33.0-1.fc45 | x86_64
kf6-kitemviews               | 0:6.33.0-1.fc45 | x86_64
kf6-kjobwidgets              | 0:6.33.0-2.fc45 | x86_64
kf6-knewstuff                | 0:6.33.0-2.fc45 | x86_64
kf6-knotifications           | 0:6.33.0-2.fc45 | x86_64
kf6-knotifyconfig            | 0:6.33.0-1.fc45 | x86_64
kf6-kpackage                 | 0:6.33.0-1.fc45 | x86_64
kf6-kparts                   | 0:6.33.0-1.fc45 | x86_64
kf6-kpeople                  | 0:6.33.0-1.fc45 | x86_64
kf6-kpty                     | 0:6.33.0-1.fc45 | x86_64
kf6-kquickcharts             | 0:6.33.0-2.fc45 | x86_64
kf6-krunner                  | 0:6.33.0-1.fc45 | x86_64
kf6-kservice                 | 0:6.33.0-1.fc45 | x86_64
kf6-kstatusnotifieritem      | 0:6.33.0-2.fc45 | x86_64
kf6-ksvg                     | 0:6.33.0-1.fc45 | x86_64
kf6-ktexteditor              | 0:6.33.0-1.fc45 | x86_64
kf6-ktexttemplate            | 0:6.33.0-1.fc45 | x86_64
kf6-ktextwidgets             | 0:6.33.0-1.fc45 | x86_64
kf6-kunitconversion          | 0:6.33.0-2.fc45 | x86_64
kf6-kuserfeedback            | 0:6.33.0-2.fc45 | x86_64
kf6-kwallet                  | 0:6.33.0-1.fc45 | x86_64
kf6-kwallet-libs             | 0:6.33.0-1.fc45 | x86_64
kf6-kwidgetsaddons           | 0:6.33.0-2.fc45 | x86_64
kf6-kwindowsystem            | 0:6.33.0-2.fc45 | x86_64
kf6-kxmlgui                  | 0:6.33.0-2.fc45 | x86_64
kf6-modemmanager-qt          | 0:6.33.0-1.fc45 | x86_64
kf6-networkmanager-qt        | 0:6.33.0-1.fc45 | x86_64
kf6-prison                   | 0:6.33.0-1.fc45 | x86_64
kf6-purpose                  | 0:6.33.0-2.fc45 | x86_64
kf6-qqc2-desktop-style       | 0:6.33.0-2.fc45 | x86_64
kf6-solid                    | 0:6.33.0-1.fc45 | x86_64
kf6-sonnet                   | 0:6.33.0-1.fc45 | x86_64
kf6-sonnet-hunspell          | 0:6.33.0-1.fc45 | x86_64
kf6-syndication              | 0:6.33.0-1.fc45 | x86_64
kf6-syntax-highlighting      | 0:6.33.0-1.fc45 | x86_64
kfind                        | 0:26.12.0-1.fc45 | x86_64
kglobalacceld                | 0:6.8.4-2.fc45 | x86_64
khelpcenter                  | 1:26.12.0-1.fc45 | x86_64
kinfocenter                  | 0:6.8.4-2.fc45 | x86_64
kio-admin                    | 0:26.12.0-1.fc45 | x86_64
kio-extras                   | 0:26.12.0-1.fc45 | x86_64
kio-fuse                     | 0:5.1.1-4.fc45 | x86_64
kio-gdrive                   | 0:26.12.0-1.fc45 | x86_64
kjournald                    | 0:26.12.0-1.fc45 | x86_64
kjournald-libs               | 0:26.12.0-1.fc45 | x86_64
kmenuedit                    | 0:6.8.4-1.fc45 | x86_64
kmod                         | 0:34.2-6.fc45 | x86_64
kmod-libs                    | 0:34.2-6.fc45 | x86_64
kmscon                       | 0:10.1.3-3.fc45 | x86_64
kmscon-freetype              | 0:10.1.3-3.fc45 | x86_64
knighttime                   | 0:6.8.4-1.fc45 | x86_64
konsole                      | 0:26.12.0-1.fc45 | x86_64
konsole-part                 | 0:26.12.0-1.fc45 | x86_64
kpartx                       | 0:0.14.3-2.fc45 | x86_64
kpipewire                    | 0:6.8.4-2.fc45 | x86_64
kpmcore                      | 0:26.12.0-1.fc45 | x86_64
kquickimageeditor-qt6        | 0:0.7.0-3.fc45 | x86_64
krb5-libs                    | 0:1.22.3-1.fc45 | i686
krb5-libs                    | 0:1.22.3-1.fc45 | x86_64
krb5-pkinit                  | 0:1.22.3-1.fc45 | x86_64
krb5-workstation             | 0:1.22.3-1.fc45 | x86_64
krdc                         | 0:26.12.0-2.fc45 | x86_64
krdc-libs                    | 0:26.12.0-2.fc45 | x86_64
krdp                         | 0:6.8.4-2.fc45 | x86_64
krdp-libs                    | 0:6.8.4-2.fc45 | x86_64
krfb                         | 0:26.12.0-1.fc45 | x86_64
krfb-libs                    | 0:26.12.0-1.fc45 | x86_64
kscreen                      | 1:6.8.4-2.fc45 | x86_64
kscreenlocker                | 0:6.8.4-2.fc45 | x86_64
ksshaskpass                  | 0:6.8.4-1.fc45 | x86_64
ksystemstats                 | 0:6.8.4-1.fc45 | x86_64
kunifiedpush                 | 0:26.12.0-1.fc45 | x86_64
kwalletmanager5              | 0:26.12.0-1.fc45 | x86_64
kwayland                     | 0:6.8.4-2.fc45 | x86_64
kwin                         | 0:6.8.4-3.fc45 | x86_64
kwin-common                  | 0:6.8.4-3.fc45 | x86_64
kwin-libs                    | 0:6.8.4-3.fc45 | x86_64
kwrite                       | 0:26.12.0-1.fc45 | x86_64
kwrited                      | 0:6.8.4-1.fc45 | x86_64
kyotocabinet-libs            | 0:1.2.80-10.fc45 | x86_64
```

</details>

<details>
<summary>Fedora Project · L (600)</summary>

```text
ladspa                       | 0:1.17-10.fc45 | x86_64
ladspa-caps-plugins          | 0:0.9.24-25.fc45 | x86_64
lame                         | 0:4.0-1.fc45 | x86_64
lame-libs                    | 0:4.0-1.fc45 | i686
lame-libs                    | 0:4.0-1.fc45 | x86_64
langpacks-core-en            | 0:4.3-3.fc45 | noarch
langpacks-en                 | 0:4.3-3.fc45 | noarch
langpacks-fonts-en           | 0:4.3-3.fc45 | noarch
langtable                    | 0:0.0.72-1.fc45 | noarch
lato-fonts                   | 0:2.015-26.fc45 | noarch
layer-shell-qt               | 0:6.8.4-2.fc45 | x86_64
lcms2                        | 0:2.16-8.fc45 | i686
lcms2                        | 0:2.16-8.fc45 | x86_64
leptonica                    | 0:1.87.0-5.fc45 | x86_64
leptonica-devel              | 0:1.87.0-5.fc45 | x86_64
less                         | 0:710-2.fc45 | x86_64
liba52                       | 0:0.7.4-54.fc45 | x86_64
libaccounts-glib             | 0:1.25-28.fc45 | x86_64
libaccounts-qt6              | 0:1.17-5.fc45 | x86_64
libacl                       | 0:2.4.0-2.fc45 | x86_64
libadwaita                   | 0:1.10.0-2.fc45 | x86_64
libaio                       | 0:0.3.111-24.fc45 | x86_64
libao                        | 0:1.2.0-32.fc45 | x86_64
libaom                       | 0:3.15.3-1.fc45 | i686
libaom                       | 0:3.15.3-1.fc45 | x86_64
libappindicator-gtk3         | 0:12.10.1-11.fc45 | x86_64
libarchive                   | 0:3.8.9-2.fc45 | x86_64
libaribcaption               | 0:1.1.1-5.fc45 | i686
libaribcaption               | 0:1.1.1-5.fc45 | x86_64
libass                       | 0:0.17.4-3.fc45 | x86_64
libassuan                    | 0:2.5.7-6.fc45 | x86_64
libasyncns                   | 0:0.8-35.fc45 | i686
libasyncns                   | 0:0.8-35.fc45 | x86_64
libatasmart                  | 0:0.19-33.fc45 | x86_64
libatomic                    | 0:16.2.1-3.fc45 | i686
libatomic                    | 0:16.2.1-3.fc45 | x86_64
libattr                      | 0:2.6.0-2.fc45 | x86_64
libavc1394                   | 0:0.5.4-28.fc45 | x86_64
libavif                      | 0:1.3.0-7.fc45 | x86_64
libb2                        | 0:0.98.1-16.fc45 | x86_64
libbabeltrace2               | 0:2.1.2-10.fc45 | x86_64
libblkid                     | 0:2.42.4-1.fc45 | i686
libblkid                     | 0:2.42.4-1.fc45 | x86_64
libblkio                     | 0:1.5.0-6.fc45 | x86_64
libblockdev                  | 0:3.6.0-1.fc45 | x86_64
libblockdev-crypto           | 0:3.6.0-1.fc45 | x86_64
libblockdev-fs               | 0:3.6.0-1.fc45 | x86_64
libblockdev-loop             | 0:3.6.0-1.fc45 | x86_64
libblockdev-mdraid           | 0:3.6.0-1.fc45 | x86_64
libblockdev-nvme             | 0:3.6.0-1.fc45 | x86_64
libblockdev-part             | 0:3.6.0-1.fc45 | x86_64
libblockdev-smart            | 0:3.6.0-1.fc45 | x86_64
libblockdev-swap             | 0:3.6.0-1.fc45 | x86_64
libblockdev-utils            | 0:3.6.0-1.fc45 | x86_64
libbluray                    | 0:1.4.0-5.fc45 | x86_64
libbluray-utils              | 0:1.4.0-5.fc45 | x86_64
libbpf                       | 2:1.7.0-2.fc45 | x86_64
libbrotli                    | 0:1.2.1-1.fc45 | i686
libbrotli                    | 0:1.2.1-1.fc45 | x86_64
libbs2b                      | 0:3.1.0-38.fc45 | x86_64
libbsd                       | 0:0.12.2-8.fc45 | x86_64
libbtrfs                     | 0:7.1-1.fc45 | x86_64
libbtrfsutil                 | 0:7.1-1.fc45 | x86_64
libburn                      | 0:1.5.8-2.fc45 | x86_64
libbytesize                  | 0:2.12-5.fc45 | x86_64
libcaca                      | 0:0.99-0.86.beta20.fc45 | x86_64
libcacard                    | 3:2.8.2-3.fc45 | x86_64
libcamera                    | 0:0.7.2-6.fc45 | x86_64
libcamera-gstreamer          | 0:0.7.2-6.fc45 | x86_64
libcamera-ipa                | 0:0.7.2-6.fc45 | x86_64
libcamera-tools              | 0:0.7.2-6.fc45 | x86_64
libcanberra                  | 0:0.30-52.fc45 | x86_64
libcanberra-backend-alsa     | 0:0.30-52.fc45 | x86_64
libcanberra-backend-gstreamer | 0:0.30-52.fc45 | x86_64
libcanberra-backend-pulse    | 0:0.30-52.fc45 | x86_64
libcanberra-gtk3             | 0:0.30-52.fc45 | x86_64
libcap                       | 0:2.78-2.fc45 | x86_64
libcap-ng                    | 0:1.0-1.fc45 | x86_64
libcap-ng-python3            | 0:1.0-1.fc45 | x86_64
libcbor                      | 0:0.14.0-3.fc45 | i686
libcbor                      | 0:0.14.0-3.fc45 | x86_64
libcdio                      | 0:2.3.0-3.fc45 | x86_64
libcdio-paranoia             | 0:10.2+2.0.2-8.fc45 | x86_64
libcec                       | 0:8.1.7-1.fc45 | x86_64
libcgroup                    | 0:3.0-11.fc45 | x86_64
libchewing                   | 0:0.13.1-4.fc45 | x86_64
libchromaprint               | 0:1.6.1-2.fc45 | x86_64
libcloudproviders            | 0:0.4.2-1.fc45 | i686
libcloudproviders            | 0:0.4.2-1.fc45 | x86_64
libcom_err                   | 0:1.47.4-2.fc45 | i686
libcom_err                   | 0:1.47.4-2.fc45 | x86_64
libconfig                    | 0:1.8.2-3.fc45 | x86_64
libcupsfilters               | 1:2.2.1^20261125.c13d9e8-3.fc45 | x86_64
libcurl                      | 0:8.21.0-13.fc45 | i686
libcurl                      | 0:8.21.0-13.fc45 | x86_64
libdaemon                    | 0:0.14-34.fc45 | x86_64
libdatrie                    | 0:0.2.14-3.fc45 | i686
libdatrie                    | 0:0.2.14-3.fc45 | x86_64
libdav1d                     | 0:1.5.5-1.fc45 | i686
libdav1d                     | 0:1.5.5-1.fc45 | x86_64
libdbusmenu                  | 0:16.04.0-32.fc45 | x86_64
libdbusmenu-gtk3             | 0:16.04.0-32.fc45 | x86_64
libdc1394                    | 0:2.2.7-10.fc45 | x86_64
libddcutil                   | 0:3.0.2-1.fc45 | x86_64
libdecor                     | 0:0.2.5-3.fc45 | i686
libdecor                     | 0:0.2.5-3.fc45 | x86_64
libdeflate                   | 0:1.27-1.fc45 | x86_64
libdex                       | 0:1.2.0-1.fc45 | x86_64
libdhash                     | 0:0.5.0-63.fc45 | x86_64
libdisplay-info              | 0:0.3.0-2.fc45 | i686
libdisplay-info              | 0:0.3.0-2.fc45 | x86_64
libdisplay-info-tools        | 0:0.3.0-2.fc45 | x86_64
libdmtx                      | 0:0.7.8-4.fc45 | x86_64
libdnf5                      | 0:5.4.10.0-1.fc45 | x86_64
libdnf5-cli                  | 0:5.4.10.0-1.fc45 | x86_64
libdnf5-plugin-expired-pgp-keys | 0:5.4.10.0-1.fc45 | x86_64
libdnf5-plugin-systemd-inhibit | 0:5.4.10.0-1.fc45 | x86_64
libdovi                      | 0:3.3.2-4.fc45 | x86_64
libdrm                       | 0:2.4.134-2.fc45 | i686
libdrm                       | 0:2.4.134-2.fc45 | x86_64
libdvdnav                    | 0:7.0.0-2.fc45 | x86_64
libdvdread                   | 0:7.1.1-1.fc45 | x86_64
libebur128                   | 0:1.2.6-16.fc45 | i686
libebur128                   | 0:1.2.6-16.fc45 | x86_64
libeconf                     | 0:0.7.9-4.fc45 | x86_64
libedit                      | 0:3.1-60.20260512cvs.fc45 | i686
libedit                      | 0:3.1-60.20260512cvs.fc45 | x86_64
libei                        | 0:1.6.0-3.fc45 | x86_64
libeis                       | 0:1.6.0-3.fc45 | x86_64
libepoxy                     | 0:1.5.10-13.fc45 | i686
libepoxy                     | 0:1.5.10-13.fc45 | x86_64
liberation-mono-fonts        | 1:2.1.5-16.fc45 | noarch
liberation-sans-fonts        | 1:2.1.5-16.fc45 | noarch
liberation-serif-fonts       | 1:2.1.5-16.fc45 | noarch
libertas-firmware            | 0:20261124-1.fc45 | noarch
libev                        | 0:4.33-16.fc45 | x86_64
libevdev                     | 0:1.13.7-1.fc45 | x86_64
libevent                     | 0:2.1.13-1.fc45 | i686
libevent                     | 0:2.1.13-1.fc45 | x86_64
libexif                      | 0:0.6.26-2.fc45 | x86_64
libfakekey                   | 0:0.3-29.fc45 | x86_64
libFAudio                    | 0:25.05-5.fc45 | i686
libFAudio                    | 0:25.05-5.fc45 | x86_64
libfdisk                     | 0:2.42.4-1.fc45 | x86_64
libfdt                       | 0:1.8.1-6.fc45 | x86_64
libffi                       | 0:3.5.2-3.fc45 | i686
libffi                       | 0:3.5.2-3.fc45 | x86_64
libfido2                     | 0:1.17.0-6.fc45 | i686
libfido2                     | 0:1.17.0-6.fc45 | x86_64
libfontenc                   | 0:1.1.10-1.fc45 | x86_64
libfprint                    | 0:1.94.100-1.fc45 | x86_64
libfsverity                  | 0:1.7-4.fc45 | x86_64
libftdi                      | 0:1.5-27.fc45 | x86_64
libfyaml                     | 0:0.8-10.fc45 | x86_64
libgbinder                   | 0:1.1.47-2.fc45 | x86_64
libgcc                       | 0:16.2.1-3.fc45 | i686
libgcc                       | 0:16.2.1-3.fc45 | x86_64
libgcrypt                    | 0:1.12.2-2.fc45 | i686
libgcrypt                    | 0:1.12.2-2.fc45 | x86_64
libgfapi0                    | 0:11.2-12.fc45 | x86_64
libgfrpc0                    | 0:11.2-12.fc45 | x86_64
libgfxdr0                    | 0:11.2-12.fc45 | x86_64
libglibutil                  | 0:1.0.82-2.fc45 | x86_64
libglusterfs0                | 0:11.2-12.fc45 | x86_64
libglvnd                     | 1:1.7.0-10.fc45 | i686
libglvnd                     | 1:1.7.0-10.fc45 | x86_64
libglvnd-egl                 | 1:1.7.0-10.fc45 | i686
libglvnd-egl                 | 1:1.7.0-10.fc45 | x86_64
libglvnd-gles                | 1:1.7.0-10.fc45 | x86_64
libglvnd-glx                 | 1:1.7.0-10.fc45 | i686
libglvnd-glx                 | 1:1.7.0-10.fc45 | x86_64
libglvnd-opengl              | 1:1.7.0-10.fc45 | x86_64
libgnomekbd                  | 0:3.28.1-10.fc45 | x86_64
libgomp                      | 0:16.2.1-3.fc45 | i686
libgomp                      | 0:16.2.1-3.fc45 | x86_64
libgpg-error                 | 0:1.61-2.fc45 | i686
libgpg-error                 | 0:1.61-2.fc45 | x86_64
libgphoto2                   | 0:2.5.33-4.fc45 | x86_64
libgs                        | 0:10.07.1-5.fc45 | x86_64
libgudev                     | 0:238-10.fc45 | x86_64
libguestfs                   | 1:1.61.7-1.fc45 | x86_64
libguestfs-appliance         | 1:1.61.7-1.fc45 | x86_64
libgusb                      | 0:0.4.9-6.fc45 | i686
libgusb                      | 0:0.4.9-6.fc45 | x86_64
libhandy                     | 0:1.8.3-16.fc45 | x86_64
libhangul                    | 0:0.2.0-6.fc45 | x86_64
libi2c                       | 0:4.4-7.fc45 | x86_64
libibverbs                   | 0:64.0-3.fc45 | x86_64
libical                      | 0:3.0.20-11.fc45 | x86_64
libICE                       | 0:1.1.2-5.fc45 | i686
libICE                       | 0:1.1.2-5.fc45 | x86_64
libicu                       | 0:78.3-9.fc45 | i686
libicu                       | 0:78.3-9.fc45 | x86_64
libidn2                      | 0:2.3.8-4.fc45 | i686
libidn2                      | 0:2.3.8-4.fc45 | x86_64
libiec61883                  | 0:1.2.0-53.fc45 | x86_64
libieee1284                  | 0:0.2.11-50.fc45 | x86_64
libiio                       | 0:0.26-12.fc45 | x86_64
libijs                       | 0:0.35-27.fc45 | x86_64
libimagequant                | 0:4.1.0-3.fc45 | x86_64
libimobiledevice             | 0:1.4.0-7.fc45 | x86_64
libimobiledevice-glue        | 0:1.3.2-2.fc45 | x86_64
libimobiledevice-utils       | 0:1.4.0-7.fc45 | x86_64
libini_config                | 0:2.0.0-63.fc45 | x86_64
libinput                     | 0:1.33.1-1.fc45 | x86_64
libinput-utils               | 0:1.33.1-1.fc45 | x86_64
libipt                       | 0:2.2-2.fc45 | x86_64
libiscsi                     | 0:1.20.3-5.fc45 | x86_64
libisoburn                   | 0:1.5.8-3.fc45 | x86_64
libisofs                     | 0:1.5.8-4.fc45 | x86_64
libjose                      | 0:14-8.fc45 | x86_64
libjpeg-turbo                | 0:3.1.4.1-2.fc45 | i686
libjpeg-turbo                | 0:3.1.4.1-2.fc45 | x86_64
libjpeg-turbo-devel          | 0:3.1.4.1-2.fc45 | x86_64
libjxl                       | 1:0.11.2-3.fc45 | i686
libjxl                       | 1:0.11.2-3.fc45 | x86_64
libkadm5                     | 0:1.22.3-1.fc45 | x86_64
libkcapi                     | 0:1.5.1-2.fc45 | x86_64
libkcapi-hasher              | 0:1.5.1-2.fc45 | x86_64
libkcapi-hmaccalc            | 0:1.5.1-2.fc45 | x86_64
libkcddb                     | 0:26.12.0-1.fc45 | x86_64
libkcddb-doc                 | 0:26.12.0-1.fc45 | noarch
libkdcraw                    | 0:26.12.0-1.fc45 | x86_64
libkexiv2-qt6                | 0:26.12.0-1.fc45 | x86_64
libkgapi                     | 0:26.12.0-1.fc45 | x86_64
libklvanc                    | 0:1.6.0-5.fc45 | x86_64
libksba                      | 0:1.8.0-3.fc45 | x86_64
libkscreen                   | 0:6.8.4-2.fc45 | x86_64
libksysguard                 | 0:6.8.4-2.fc45 | x86_64
libksysguard-common          | 0:6.8.4-2.fc45 | x86_64
libkworkspace6               | 0:6.8.4-2.fc45 | x86_64
liblastlog2                  | 0:2.42.4-1.fc45 | x86_64
liblc3                       | 0:1.1.3-9.fc45 | i686
liblc3                       | 0:1.1.3-9.fc45 | x86_64
libldac                      | 0:2.0.2.6-1.fc45 | i686
libldac                      | 0:2.0.2.6-1.fc45 | x86_64
libldb                       | 2:4.25.3-1.fc45 | x86_64
libldm                       | 0:0.2.5-4.fc45 | x86_64
liblerc                      | 0:4.3.1-1.fc45 | i686
liblerc                      | 0:4.3.1-1.fc45 | x86_64
liblerc-devel                | 0:4.3.1-1.fc45 | x86_64
libliftoff                   | 0:0.5.0-6.fc45 | x86_64
liblouis                     | 0:3.33.0-9.fc45 | x86_64
liblouis-tables              | 0:3.33.0-9.fc45 | noarch
liblouisutdml                | 0:2.12.0-10.fc45 | x86_64
liblouisutdml-utils          | 0:2.12.0-10.fc45 | x86_64
liblqr-1                     | 0:0.4.2-30.fc45 | x86_64
libluksmeta                  | 0:11-1.fc45 | x86_64
libmanette                   | 0:0.2.13-9.fc45 | x86_64
libmaxminddb                 | 0:1.14.1-1.fc45 | x86_64
libmbim                      | 0:1.32.0-4.fc45 | x86_64
libmbim-utils                | 0:1.32.0-4.fc45 | x86_64
libmd                        | 0:1.3.0-1.fc45 | x86_64
libmng                       | 0:2.0.3-26.fc45 | x86_64
libmnl                       | 0:1.0.5-10.fc45 | x86_64
libmodplug                   | 1:0.8.9.0-30.fc45 | x86_64
libmodulemd                  | 0:2.15.4-1.fc45 | x86_64
libmount                     | 0:2.42.4-1.fc45 | i686
libmount                     | 0:2.42.4-1.fc45 | x86_64
libmpc                       | 0:1.4.1-2.fc45 | x86_64
libmpeg2                     | 0:0.5.1-34.fc45 | x86_64
libmspack                    | 0:0.10.1-0.17.alpha.fc45 | x86_64
libmtp                       | 0:1.1.22-4.fc45 | x86_64
libmusicbrainz5              | 0:5.1.0-32.fc45 | x86_64
libmysofa                    | 0:1.3.5-1.fc45 | x86_64
libnbd                       | 0:1.25.9-1.fc45 | x86_64
libndp                       | 0:1.9-6.fc45 | x86_64
libnet                       | 0:1.3-8.fc45 | x86_64
libnetapi                    | 2:4.25.3-1.fc45 | x86_64
libnetfilter_conntrack       | 0:1.1.1-2.fc45 | x86_64
libnfnetlink                 | 0:1.0.2-2.fc45 | x86_64
libnfs                       | 0:6.0.2-9.fc45 | x86_64
libnfsidmap                  | 1:2.9.2-1.rc1.fc45.1 | x86_64
libnftnl                     | 0:1.3.1-3.fc45 | x86_64
libnghttp2                   | 0:1.69.0-6.fc45 | i686
libnghttp2                   | 0:1.69.0-6.fc45 | x86_64
libnghttp3                   | 0:1.19.0-1.fc45 | i686
libnghttp3                   | 0:1.19.0-1.fc45 | x86_64
libnice                      | 0:0.1.23-3.fc45 | x86_64
libnl3                       | 0:3.12.0-4.fc45 | x86_64
libnotify                    | 0:0.8.9-1.fc45 | x86_64
libnsl                       | 0:2.44-3.fc45 | i686
libnsl                       | 0:2.44-3.fc45 | x86_64
libnsl2                      | 0:2.0.1-6.fc45 | x86_64
libntlm                      | 0:1.8-5.fc45 | x86_64
libnvme                      | 0:1.16.2-1.fc45 | x86_64
libobjc                      | 0:16.2.1-3.fc45 | x86_64
liboeffis                    | 0:1.6.0-3.fc45 | x86_64
libogg                       | 2:1.3.6-4.fc45 | i686
libogg                       | 2:1.3.6-4.fc45 | x86_64
libopenjph                   | 0:0.31.0-1.fc45 | i686
libopenjph                   | 0:0.31.0-1.fc45 | x86_64
libopenmpt                   | 0:0.8.10-1.fc45 | x86_64
libopusenc                   | 0:0.3-3.fc45 | x86_64
libosinfo                    | 0:1.12.0-12.fc45 | x86_64
libpanel                     | 0:1.10.4-8.fc45 | x86_64
libpaper                     | 1:2.1.1-11.fc45 | x86_64
libpasswdqc                  | 0:2.0.3-10.fc45 | x86_64
libpcap                      | 14:1.11.1-1.fc45 | x86_64
libpciaccess                 | 0:0.16-18.fc45 | i686
libpciaccess                 | 0:0.16-18.fc45 | x86_64
libpfm                       | 0:4.14.1-2.fc45 | x86_64
libphodav                    | 0:3.0-15.fc45 | x86_64
libpinyin                    | 0:2.11.91-3.fc45 | x86_64
libpinyin-data               | 0:2.11.91-3.fc45 | x86_64
libpipeline                  | 0:1.5.8-5.fc45 | x86_64
libpkgconf                   | 0:2.5.1-2.fc45 | x86_64
libplacebo                   | 0:7.360.1-4.fc45 | x86_64
libplasma                    | 0:6.8.4-2.fc45 | x86_64
libplist                     | 0:2.7.0-4.fc45 | x86_64
libpmem                      | 0:2.1.3-2.fc45 | x86_64
libpmemobj                   | 0:2.1.3-2.fc45 | x86_64
libpng                       | 2:1.6.59-1.fc45 | i686
libpng                       | 2:1.6.59-1.fc45 | x86_64
libpng-devel                 | 2:1.6.59-1.fc45 | x86_64
libppd                       | 1:2.1.1-6.fc45 | x86_64
libproxy                     | 0:0.5.12-3.fc45 | i686
libproxy                     | 0:0.5.12-3.fc45 | x86_64
libproxy-bin                 | 0:0.5.12-3.fc45 | x86_64
libpskc                      | 0:2.6.14-4.fc45 | x86_64
libpsl                       | 0:0.23.1-1.fc45 | i686
libpsl                       | 0:0.23.1-1.fc45 | x86_64
libpwquality                 | 0:1.4.5-18.fc45 | x86_64
libqalculate                 | 0:5.11.0-3.fc45 | x86_64
libqb                        | 0:2.0.10-3.fc45 | x86_64
libqmi                       | 0:1.36.0-4.fc45 | x86_64
libqmi-utils                 | 0:1.36.0-4.fc45 | x86_64
libqrtr-glib                 | 0:1.2.2-10.fc45 | x86_64
libquadmath                  | 0:16.2.1-3.fc45 | x86_64
librabbitmq                  | 0:0.18.1-1.fc45 | x86_64
librados2                    | 2:21.2.0-3.fc45 | x86_64
libraqm                      | 0:0.10.1-5.fc45 | x86_64
libratbag-ratbagd            | 0:0.18-6.fc45 | x86_64
LibRaw                       | 0:0.22.3-1.fc45 | x86_64
libraw1394                   | 0:2.1.2-39.fc45 | x86_64
librbd1                      | 2:21.2.0-3.fc45 | x86_64
librdmacm                    | 0:64.0-3.fc45 | x86_64
librepo                      | 0:1.22.1-1.fc45 | x86_64
libreport-filesystem         | 0:2.17.15-14.fc45 | noarch
librist                      | 0:0.2.11-2.fc45 | x86_64
librsvg2                     | 0:2.63.4-1.fc45 | i686
librsvg2                     | 0:2.63.4-1.fc45 | x86_64
librtmp                      | 0:2.6-6.fc45 | x86_64
libsamplerate                | 0:0.2.2-13.fc45 | x86_64
libsane-airscan              | 0:0.99.38-1.fc45 | x86_64
libsane-hpaio                | 0:3.26.6-3.fc45 | x86_64
libsbc                       | 0:2.2-1.fc45 | i686
libsbc                       | 0:2.2-1.fc45 | x86_64
libseat                      | 0:0.9.3-2.fc45 | x86_64
libseccomp                   | 0:2.6.1-3.fc45 | i686
libseccomp                   | 0:2.6.1-3.fc45 | x86_64
libsecret                    | 0:0.21.8.2-2.fc45 | x86_64
libselinux                   | 0:3.11-5.fc45 | i686
libselinux                   | 0:3.11-5.fc45 | x86_64
libselinux-utils             | 0:3.11-5.fc45 | x86_64
libsemanage                  | 0:3.11-4.fc45 | x86_64
libsepol                     | 0:3.11-2.fc45 | i686
libsepol                     | 0:3.11-2.fc45 | x86_64
libshaderc                   | 0:2026.4-2.fc45 | x86_64
libshout                     | 0:2.4.6-12.fc45 | x86_64
libsigc++30                  | 0:3.8.1-2.fc45 | x86_64
libslirp                     | 0:4.9.3-2.fc45 | x86_64
libSM                        | 0:1.2.5-5.fc45 | x86_64
libsmartcols                 | 0:2.42.4-1.fc45 | x86_64
libsmbclient                 | 2:4.25.3-1.fc45 | x86_64
libsndfile                   | 0:1.2.2-12.fc45 | i686
libsndfile                   | 0:1.2.2-12.fc45 | x86_64
libsodium                    | 0:1.0.22-2.fc45 | x86_64
libsolv                      | 0:0.7.41-1.fc45 | x86_64
libsoup3                     | 0:3.8.2-2.fc45 | i686
libsoup3                     | 0:3.8.2-2.fc45 | x86_64
libsrtp                      | 0:2.8.0-3.fc45 | x86_64
libss                        | 0:1.47.4-2.fc45 | x86_64
libssh                       | 0:0.12.2-1.fc45 | i686
libssh                       | 0:0.12.2-1.fc45 | x86_64
libssh-config                | 0:0.12.2-1.fc45 | noarch
libssh2                      | 0:1.11.1-10.fc45 | x86_64
libsss_certmap               | 0:2.13.2-2.fc45 | x86_64
libsss_idmap                 | 0:2.13.2-2.fc45 | x86_64
libsss_nss_idmap             | 0:2.13.2-2.fc45 | x86_64
libsss_sudo                  | 0:2.13.2-2.fc45 | x86_64
libstdc++                    | 0:16.2.1-3.fc45 | i686
libstdc++                    | 0:16.2.1-3.fc45 | x86_64
libstemmer                   | 0:3.2.1-1.fc45 | i686
libstemmer                   | 0:3.2.1-1.fc45 | x86_64
libsysprof                   | 0:51.0-1.fc45 | x86_64
libtalloc                    | 0:2.5.0-2.fc45 | x86_64
libtasn1                     | 0:4.21.0-2.fc45 | i686
libtasn1                     | 0:4.21.0-2.fc45 | x86_64
libtatsu                     | 0:1.0.5-2.fc45 | x86_64
libtdb                       | 0:1.4.15-4.fc45 | x86_64
libtevent                    | 0:0.17.4-3.fc45 | x86_64
libtextstyle                 | 0:1.0-6.fc45 | x86_64
libthai                      | 0:0.1.30-3.fc45 | i686
libthai                      | 0:0.1.30-3.fc45 | x86_64
libtheora                    | 1:1.1.1-42.fc45 | i686
libtheora                    | 1:1.1.1-42.fc45 | x86_64
libtiff                      | 0:4.7.2-3.fc45 | i686
libtiff                      | 0:4.7.2-3.fc45 | x86_64
libtiff-devel                | 0:4.7.2-3.fc45 | x86_64
libtinysparql                | 0:3.12.0-2.fc45 | i686
libtinysparql                | 0:3.12.0-2.fc45 | x86_64
libtirpc                     | 0:1.3.8-0.rc1.fc45 | x86_64
libtommath                   | 0:1.3.1~rc1-8.fc45 | x86_64
libtool-ltdl                 | 0:2.5.4-11.fc45 | i686
libtool-ltdl                 | 0:2.5.4-11.fc45 | x86_64
libtpms                      | 0:0.10.2-5.fc45 | x86_64
libtraceevent                | 0:1.8.4-6.fc45 | x86_64
libtsm                       | 0:4.8.1-1.fc45 | x86_64
libudfread                   | 0:1.2.0-4.fc45 | x86_64
libudisks2                   | 0:2.12.0-1.fc45 | x86_64
libultrahdr                  | 0:1.4.0^20251202git8cbc983-2.fc45 | x86_64
libunibreak                  | 0:6.1-5.fc45 | x86_64
libunistring                 | 0:1.1-12.fc45 | i686
libunistring                 | 0:1.1-12.fc45 | x86_64
libunity-gtk3-parser         | 0:0.0.0+17.04.20170403-25.fc45 | x86_64
libunwind                    | 0:1.8.3-4.fc45 | x86_64
liburing                     | 0:2.15-1.fc45 | x86_64
libusb1                      | 0:1.0.30-2.fc45 | i686
libusb1                      | 0:1.0.30-2.fc45 | x86_64
libusbmuxd                   | 0:2.1.1-2.fc45 | x86_64
libutempter                  | 0:1.2.1-21.fc45 | x86_64
libuuid                      | 0:2.42.4-1.fc45 | i686
libuuid                      | 0:2.42.4-1.fc45 | x86_64
libuv                        | 1:1.52.1-2.fc45 | x86_64
libv4l                       | 0:1.32.0-4.fc45 | x86_64
libva-utils                  | 0:2.24.0-2.fc45 | x86_64
libvdpau                     | 0:1.5-12.fc45 | i686
libvdpau                     | 0:1.5-12.fc45 | x86_64
libverto                     | 0:0.3.2-13.fc45 | i686
libverto                     | 0:0.3.2-13.fc45 | x86_64
libverto-libev               | 0:0.3.2-13.fc45 | x86_64
libvirt                      | 0:12.6.0-4.fc45 | x86_64
libvirt-client               | 0:12.6.0-4.fc45 | x86_64
libvirt-client-qemu          | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon               | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-common        | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-config-network | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-config-nwfilter | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-ch     | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-interface | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-libxl  | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-lxc    | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-network | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-nodedev | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-nwfilter | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-qemu   | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-secret | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-storage | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-storage-core | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-storage-disk | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-storage-gluster | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-storage-iscsi | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-storage-iscsi-direct | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-storage-logical | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-storage-mpath | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-storage-rbd | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-storage-scsi | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-driver-vbox   | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-lock          | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-log           | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-plugin-lockd  | 0:12.6.0-4.fc45 | x86_64
libvirt-daemon-proxy         | 0:12.6.0-4.fc45 | x86_64
libvirt-glib                 | 0:5.0.0-11.fc45 | x86_64
libvirt-libs                 | 0:12.6.0-4.fc45 | x86_64
libvisual                    | 1:0.4.2-4.fc44 | x86_64
libvmaf                      | 0:3.2.1-1.fc45 | x86_64
libvncserver                 | 0:0.9.15-9.fc45 | x86_64
libvorbis                    | 1:1.3.7-21.fc45 | i686
libvorbis                    | 1:1.3.7-21.fc45 | x86_64
libvpl                       | 1:2.17.0-2.fc45 | x86_64
libvpx                       | 0:1.17.0-1.fc45 | i686
libvpx                       | 0:1.17.0-1.fc45 | x86_64
libwacom                     | 0:2.20.1-1.fc45 | x86_64
libwacom-data                | 0:2.20.1-1.fc45 | noarch
libwayland-client            | 0:1.26.0-3.fc45 | i686
libwayland-client            | 0:1.26.0-3.fc45 | x86_64
libwayland-cursor            | 0:1.26.0-3.fc45 | i686
libwayland-cursor            | 0:1.26.0-3.fc45 | x86_64
libwayland-egl               | 0:1.26.0-3.fc45 | i686
libwayland-egl               | 0:1.26.0-3.fc45 | x86_64
libwayland-server            | 0:1.26.0-3.fc45 | x86_64
libwbclient                  | 2:4.25.3-1.fc45 | x86_64
libwebp                      | 0:1.6.0-4.fc45 | i686
libwebp                      | 0:1.6.0-4.fc45 | x86_64
libwebp-devel                | 0:1.6.0-4.fc45 | x86_64
libwinpr                     | 2:3.34.2-1.fc45 | x86_64
libwmf-lite                  | 0:0.2.17-1.fc45 | x86_64
libwnck3                     | 0:43.3-8.fc45 | x86_64
libwsman1                    | 0:2.8.1-22.fc45 | x86_64
libX11                       | 0:1.8.13-3.fc45 | i686
libX11                       | 0:1.8.13-3.fc45 | x86_64
libX11-common                | 0:1.8.13-3.fc45 | noarch
libX11-xcb                   | 0:1.8.13-3.fc45 | i686
libX11-xcb                   | 0:1.8.13-3.fc45 | x86_64
libXau                       | 0:1.0.12-5.fc45 | i686
libXau                       | 0:1.0.12-5.fc45 | x86_64
libXaw                       | 0:1.0.16-6.fc45 | x86_64
libxcb                       | 0:1.17.0-8.fc45 | i686
libxcb                       | 0:1.17.0-8.fc45 | x86_64
libXcomposite                | 0:0.4.6-8.fc45 | i686
libXcomposite                | 0:0.4.6-8.fc45 | x86_64
libxcrypt                    | 0:4.5.2-4.fc45 | i686
libxcrypt                    | 0:4.5.2-4.fc45 | x86_64
libxcrypt-compat             | 0:4.5.2-4.fc45 | x86_64
libxcrypt-devel              | 0:4.5.2-4.fc45 | x86_64
libXcursor                   | 0:1.2.3-5.fc45 | i686
libXcursor                   | 0:1.2.3-5.fc45 | x86_64
libxcvt                      | 0:0.1.2-12.fc45 | x86_64
libXdamage                   | 0:1.1.6-8.fc45 | i686
libXdamage                   | 0:1.1.6-8.fc45 | x86_64
libXdmcp                     | 0:1.1.5-6.fc45 | x86_64
libxdo                       | 1:4.20260303.1-1.fc45 | x86_64
libxdp                       | 0:1.6.3-2.fc45 | x86_64
libXext                      | 0:1.3.6-6.fc45 | i686
libXext                      | 0:1.3.6-6.fc45 | x86_64
libXfixes                    | 0:6.0.1-8.fc45 | i686
libXfixes                    | 0:6.0.1-8.fc45 | x86_64
libXfont2                    | 0:2.0.10-1.fc45 | x86_64
libXft                       | 0:2.3.8-11.fc45 | i686
libXft                       | 0:2.3.8-11.fc45 | x86_64
libXi                        | 0:1.8.4-1.fc45 | i686
libXi                        | 0:1.8.4-1.fc45 | x86_64
libXinerama                  | 0:1.1.5-11.fc45 | i686
libXinerama                  | 0:1.1.5-11.fc45 | x86_64
libxkbcommon                 | 0:1.13.1-4.fc45 | i686
libxkbcommon                 | 0:1.13.1-4.fc45 | x86_64
libxkbcommon-x11             | 0:1.13.1-4.fc45 | x86_64
libxkbfile                   | 0:1.1.3-6.fc45 | x86_64
libxklavier                  | 0:5.4-32.fc45 | x86_64
libxml2                      | 0:2.15.4-1.fc45 | i686
libxml2                      | 0:2.15.4-1.fc45 | x86_64
libxml2_2.13                 | 0:2.13.9-4.fc45 | x86_64
libxmlb                      | 0:0.3.30-1.fc45 | x86_64
libXmu                       | 0:1.2.1-6.fc45 | x86_64
libXpm                       | 0:3.5.19-4.fc45 | x86_64
libXrandr                    | 0:1.5.4-8.fc45 | i686
libXrandr                    | 0:1.5.4-8.fc45 | x86_64
libXrender                   | 0:0.9.12-5.fc45 | i686
libXrender                   | 0:0.9.12-5.fc45 | x86_64
libXres                      | 0:1.2.2-8.fc45 | x86_64
libXScrnSaver                | 0:1.2.5-2.fc45 | x86_64
libxshmfence                 | 0:1.3.2-9.fc45 | i686
libxshmfence                 | 0:1.3.2-9.fc45 | x86_64
libxslt                      | 0:1.1.43-10.fc45 | x86_64
libXt                        | 0:1.3.1-5.fc45 | x86_64
libXtst                      | 0:1.2.5-5.fc45 | i686
libXtst                      | 0:1.2.5-5.fc45 | x86_64
libXv                        | 0:1.0.13-5.fc45 | x86_64
libXxf86dga                  | 0:1.1.6-8.fc45 | x86_64
libXxf86vm                   | 0:1.1.6-5.fc45 | i686
libXxf86vm                   | 0:1.1.6-5.fc45 | x86_64
libyaml                      | 0:0.2.5-19.fc45 | x86_64
libyubikey                   | 0:1.13-28.fc45 | x86_64
libyuv                       | 0:0-0.63.20260213git6067afd.fc45 | x86_64
libzip                       | 0:1.12.1-1.fc45 | x86_64
libzstd                      | 0:1.6.0-1.fc45 | i686
libzstd                      | 0:1.6.0-1.fc45 | x86_64
libzstd-devel                | 0:1.6.0-1.fc45 | x86_64
lilv-libs                    | 0:0.28.0-3.fc45 | x86_64
linux-firmware               | 0:20261124-1.fc45 | noarch
linux-firmware-whence        | 0:20261124-1.fc45 | noarch
linuxconsoletools            | 0:1.8.1-12.fc45 | x86_64
lksctp-tools                 | 0:1.0.21-4.fc45 | x86_64
lld22-libs                   | 0:22.1.8-2.fc45 | x86_64
llvm-filesystem              | 0:23.1.8-2.fc45 | i686
llvm-filesystem              | 0:23.1.8-2.fc45 | x86_64
llvm-libs                    | 0:23.1.8-2.fc45 | i686
llvm-libs                    | 0:23.1.8-2.fc45 | x86_64
llvm22-filesystem            | 0:22.1.8-2.fc45 | x86_64
llvm22-libs                  | 0:22.1.8-2.fc45 | x86_64
lm_sensors                   | 0:3.6.0-25.fc45 | x86_64
lm_sensors-libs              | 0:3.6.0-25.fc45 | i686
lm_sensors-libs              | 0:3.6.0-25.fc45 | x86_64
lmdb-libs                    | 0:0.9.34-3.fc45 | x86_64
lockdev                      | 0:1.0.4-0.55.20111007git.fc45 | x86_64
logrotate                    | 0:3.22.0-6.fc45 | x86_64
lpcnetfreedv                 | 0:0.5-11.fc45 | i686
lpcnetfreedv                 | 0:0.5-11.fc45 | x86_64
lrzsz                        | 0:0.12.20-77.fc45 | x86_64
lsb_release                  | 0:3.3-9.fc45 | noarch
lshw                         | 0:B.02.20-12.fc45 | x86_64
lsof                         | 0:4.99.6-2.fc45 | x86_64
lsscsi                       | 0:0.32-17.fc45 | x86_64
lttng-ust                    | 0:2.15.1-4.fc45 | x86_64
lua-libs                     | 0:5.5.1-2.fc45 | x86_64
luajit                       | 0:2.1.1767980792-2.fc45 | x86_64
luksmeta                     | 0:11-1.fc45 | x86_64
lutris                       | 0:0.5.23-2.fc45 | x86_64
lvm2                         | 0:2.03.43-2.fc45 | x86_64
lvm2-libs                    | 0:2.03.43-2.fc45 | x86_64
lxc                          | 0:7.0.0-1.fc45 | x86_64
lxc-libs                     | 0:7.0.0-1.fc45 | x86_64
lxc-templates                | 0:7.0.0-1.fc45 | x86_64
lxcfs                        | 0:7.0.0-1.fc45 | x86_64
lz4-libs                     | 0:1.10.0-5.fc45 | x86_64
lzip                         | 0:1.26-2.fc45 | x86_64
lzo                          | 0:2.10-17.fc45 | i686
lzo                          | 0:2.10-17.fc45 | x86_64
lzop                         | 0:1.04-19.fc45 | x86_64
```

</details>

<details>
<summary>Fedora Project · M–O (169)</summary>

```text
m17n-db                      | 0:1.8.20-1.fc45 | noarch
m17n-lib                     | 0:1.8.7-1.fc45 | x86_64
m4                           | 0:1.4.21-3.fc45 | x86_64
madan-fonts                  | 0:2.000-44.fc45 | noarch
mailcap                      | 0:2.1.54-11.fc45 | noarch
make                         | 1:4.4.1-13.fc45 | x86_64
malcontent-libs              | 0:0.14.0-8.fc45 | x86_64
man-db                       | 0:2.13.1-4.fc45 | x86_64
man-pages                    | 0:6.13-6.fc45 | noarch
mariadb                      | 3:12.3.4-4.fc45 | x86_64
mariadb-backup               | 3:12.3.4-4.fc45 | x86_64
mariadb-common               | 3:12.3.4-4.fc45 | noarch
mariadb-connector-c          | 0:3.4.12-1.fc45 | x86_64
mariadb-connector-c-config   | 0:3.4.12-1.fc45 | noarch
mariadb-cracklib-password-check | 3:12.3.4-4.fc45 | x86_64
mariadb-errmsg               | 3:12.3.4-4.fc45 | noarch
mariadb-gssapi-server        | 3:12.3.4-4.fc45 | x86_64
mariadb-server               | 3:12.3.4-4.fc45 | x86_64
mbedtls                      | 0:3.6.8-1.fc45 | x86_64
mcelog                       | 3:214-1.fc45 | x86_64
md4c                         | 0:0.5.3-2.fc45 | x86_64
mdadm                        | 0:4.6-3.fc45 | x86_64
mdevctl                      | 0:1.4.0-5.fc45 | x86_64
media-player-info            | 0:23-21.fc45 | noarch
memstrack                    | 0:0.2.5-9.fc45 | x86_64
mesa-libGLU                  | 0:9.0.3-9.fc45 | x86_64
microcode_ctl                | 2:2.1-76.fc45 | x86_64
miniupnpc                    | 0:2.3.3-8.fc45 | x86_64
minizip-ng-compat            | 0:4.1.0-5.fc45 | x86_64
mkpasswd                     | 0:5.6.6-2.fc45 | x86_64
mobile-broadband-provider-info | 0:20240407-7.fc45 | noarch
ModemManager                 | 0:1.24.2-5.fc45 | x86_64
ModemManager-glib            | 0:1.24.2-5.fc45 | x86_64
mokutil                      | 2:0.7.2-7.fc45 | x86_64
mpage                        | 0:2.5.7-25.fc45 | x86_64
mpdecimal                    | 0:4.0.1-4.fc45 | x86_64
mpfr                         | 0:4.2.2-4.fc45 | x86_64
mpg123-libs                  | 0:1.33.6-3.fc45 | i686
mpg123-libs                  | 0:1.33.6-3.fc45 | x86_64
msedit                       | 0:1.2.0^1.e16b4ab-8.fc45 | x86_64
mt7xxx-firmware              | 0:20261124-1.fc45 | noarch
mtdev                        | 0:1.1.6-13.fc45 | x86_64
mtools                       | 0:4.0.50-1.fc45 | x86_64
mtr                          | 2:0.96-2.fc45 | x86_64
mysql-selinux                | 0:1.0.18-2.fc45 | noarch
nano                         | 0:9.2-1.fc45 | x86_64
nano-default-editor          | 0:9.2-1.fc45 | noarch
ncurses                      | 0:6.6-3.fc45 | x86_64
ncurses-base                 | 0:6.6-3.fc45 | noarch
ncurses-libs                 | 0:6.6-3.fc45 | i686
ncurses-libs                 | 0:6.6-3.fc45 | x86_64
ndctl-libs                   | 0:86-1.fc45 | x86_64
neon                         | 0:0.37.1-4.fc45 | x86_64
net-snmp-libs                | 1:5.9.5.2-12.fc45 | x86_64
net-tools                    | 0:2.0-0.79.20160912git.fc45 | x86_64
netavark                     | 2:2.1.0-1.fc45 | x86_64
nettle                       | 0:4.0-5.fc45 | i686
nettle                       | 0:4.0-5.fc45 | x86_64
nettle3.10                   | 0:3.10.1-7.fc45 | x86_64
NetworkManager               | 1:1.58.1-4.fc45 | x86_64
NetworkManager-adsl          | 1:1.58.1-4.fc45 | x86_64
NetworkManager-bluetooth     | 1:1.58.1-4.fc45 | x86_64
NetworkManager-config-connectivity-fedora | 1:1.58.1-4.fc45 | noarch
NetworkManager-libnm         | 1:1.58.1-4.fc45 | i686
NetworkManager-libnm         | 1:1.58.1-4.fc45 | x86_64
NetworkManager-openconnect   | 0:1.2.10-14.fc45 | x86_64
NetworkManager-openvpn       | 1:1.12.5-5.fc45 | x86_64
NetworkManager-ppp           | 1:1.58.1-4.fc45 | x86_64
NetworkManager-wifi          | 1:1.58.1-4.fc45 | x86_64
NetworkManager-wwan          | 1:1.58.1-4.fc45 | x86_64
newt                         | 0:0.52.25-9.fc45 | x86_64
nfs-client-utils             | 1:2.9.2-1.rc1.fc45.1 | x86_64
nfs-common-utils             | 1:2.9.2-1.rc1.fc45.1 | x86_64
nfs-utils                    | 1:2.9.2-1.rc1.fc45.1 | x86_64
nfsv3-client-utils           | 1:2.9.2-1.rc1.fc45.1 | x86_64
nfsv4-client-utils           | 1:2.9.2-1.rc1.fc45.1 | x86_64
nftables                     | 1:1.1.6-4.fc45 | x86_64
nftables-services            | 1:1.1.6-4.fc45 | noarch
ngtcp2                       | 0:1.22.1-3.fc45 | i686
ngtcp2                       | 0:1.22.1-3.fc45 | x86_64
ngtcp2-crypto-gnutls         | 0:1.22.1-3.fc45 | x86_64
ngtcp2-crypto-ossl           | 0:1.22.1-3.fc45 | i686
ngtcp2-crypto-ossl           | 0:1.22.1-3.fc45 | x86_64
nicstat                      | 0:1.95-29.fc45 | x86_64
nilfs-utils                  | 0:2.2.11-9.fc45 | x86_64
npth                         | 0:1.8-5.fc45 | x86_64
nspr                         | 0:4.41.0-2.fc45 | i686
nspr                         | 0:4.41.0-2.fc45 | x86_64
nss                          | 0:3.135.0-1.fc45 | i686
nss                          | 0:3.135.0-1.fc45 | x86_64
nss-altfiles                 | 0:2.23.0-10.fc45 | x86_64
nss-mdns                     | 0:0.15.1-29.fc45 | x86_64
nss-softokn                  | 0:3.135.0-1.fc45 | i686
nss-softokn                  | 0:3.135.0-1.fc45 | x86_64
nss-softokn-freebl           | 0:3.135.0-1.fc45 | i686
nss-softokn-freebl           | 0:3.135.0-1.fc45 | x86_64
nss-sysinit                  | 0:3.135.0-1.fc45 | x86_64
nss-util                     | 0:3.135.0-1.fc45 | i686
nss-util                     | 0:3.135.0-1.fc45 | x86_64
ntfs-3g                      | 2:2026.2.25-3.fc45 | x86_64
ntfs-3g-libs                 | 2:2026.2.25-3.fc45 | x86_64
ntfs-3g-system-compression   | 0:1.1-3.fc45 | x86_64
ntfsprogs                    | 2:2026.2.25-3.fc45 | x86_64
ntsync-autoload              | 0:11.23-1.fc45 | noarch
numactl                      | 0:2.0.19-5.fc45 | x86_64
numactl-libs                 | 0:2.0.19-5.fc45 | i686
numactl-libs                 | 0:2.0.19-5.fc45 | x86_64
numad                        | 0:0.5-51.20251104git.fc45 | x86_64
nvidia-gpu-firmware          | 0:20261124-1.fc45 | noarch
nvme-cli                     | 0:2.16-6.fc45 | x86_64
nvtop                        | 0:3.4.0-1.fc45 | x86_64
nxpwireless-firmware         | 0:20261124-1.fc45 | noarch
obs-studio-plugin-vkcapture-hook-libs | 0:1.5.6-1.fc45 | i686
obs-studio-plugin-vkcapture-hook-libs | 0:1.5.6-1.fc45 | x86_64
ocean-sound-theme            | 0:6.8.4-1.fc45 | noarch
ocfs2-tools                  | 0:1.8.9-3.fc45 | x86_64
oniguruma                    | 0:6.9.10-5.fc45 | x86_64
onnx-libs                    | 0:1.21.0-5.fc45 | x86_64
onnxruntime                  | 0:1.26.0-13.fc45 | x86_64
open-sans-fonts              | 0:1.10-26.fc45 | noarch
open-vm-tools                | 0:13.1.10-2.fc45 | x86_64
open-vm-tools-desktop        | 0:13.1.10-2.fc45 | x86_64
openal-soft                  | 0:1.24.2-10.fc45 | i686
openal-soft                  | 0:1.24.2-10.fc45 | x86_64
openapv-libs                 | 0:1.1.3.0-1.fc45 | i686
openapv-libs                 | 0:1.1.3.0-1.fc45 | x86_64
openbios                     | 1:20240913-3.gitc3a19c1.fc45 | noarch
opencl-filesystem            | 0:1.0-25.fc45 | noarch
OpenCL-ICD-Loader            | 0:3.1-1.20260519gitb7bd280.fc45 | i686
OpenCL-ICD-Loader            | 0:3.1-1.20260519gitb7bd280.fc45 | x86_64
openconnect                  | 0:9.21-3.fc45 | x86_64
opencore-amr                 | 0:0.1.6-11.fc45 | i686
opencore-amr                 | 0:0.1.6-11.fc45 | x86_64
openexr-libs                 | 0:3.4.13-2.fc45 | x86_64
openjpeg                     | 0:2.5.4-5.fc45 | i686
openjpeg                     | 0:2.5.4-5.fc45 | x86_64
openldap                     | 0:2.6.16-1.fc45 | i686
openldap                     | 0:2.6.16-1.fc45 | x86_64
openpace                     | 0:1.1.4-4.fc45 | x86_64
openpgm                      | 0:5.3.128-7.fc45 | x86_64
openrgb-udev-rules           | 0:1.0~rc2-4.20260126git74cbdcc.fc45 | noarch
opensc                       | 0:0.27.1-12.fc45 | x86_64
opensc-libs                  | 0:0.27.1-12.fc45 | x86_64
openssh                      | 0:10.6p1-1.fc45 | x86_64
openssh-askpass              | 0:10.6p1-1.fc45 | x86_64
openssh-clients              | 0:10.6p1-1.fc45 | x86_64
openssh-server               | 0:10.6p1-1.fc45 | x86_64
openssl                      | 1:4.0.4-1.fc45 | x86_64
openssl-devel                | 1:4.0.4-1.fc45 | x86_64
openssl-libs                 | 1:4.0.4-1.fc45 | i686
openssl-libs                 | 1:4.0.4-1.fc45 | x86_64
openssl3-libs                | 1:3.5.9-1.fc45 | x86_64
openvpn                      | 0:2.7.10-1.fc45 | x86_64
openxr                       | 0:1.1.65-1.fc45 | x86_64
openxr-libs                  | 0:1.1.65-1.fc45 | x86_64
opus                         | 0:1.6-3.fc45 | i686
opus                         | 0:1.6-3.fc45 | x86_64
opus-tools                   | 0:0.2-21.fc45 | x86_64
opusfile                     | 0:0.12-20.fc45 | x86_64
orc                          | 0:0.4.41-4.fc45 | x86_64
orca                         | 0:51.2-1.fc45 | noarch
os-prober                    | 0:1.81-13.fc45 | x86_64
osinfo-db                    | 0:20251212-2.fc45 | noarch
osinfo-db-tools              | 0:1.12.0-10.fc45 | x86_64
ostree                       | 0:2026.4-1.fc45 | x86_64
ostree-libs                  | 0:2026.4-1.fc45 | x86_64
oxygen-cursor-themes         | 0:6.8.4-2.fc45 | noarch
oxygen-icon-theme            | 1:6.33.0-1.fc45 | noarch
oxygen-sounds                | 0:6.8.4-1.fc45 | noarch
```

</details>

<details>
<summary>Fedora Project · P (355)</summary>

```text
p11-kit                      | 0:0.26.6-1.fc45 | i686
p11-kit                      | 0:0.26.6-1.fc45 | x86_64
p11-kit-server               | 0:0.26.6-1.fc45 | x86_64
p11-kit-trust                | 0:0.26.6-1.fc45 | x86_64
PackageKit-Qt6               | 0:1.1.4-5.fc45 | x86_64
paktype-naskh-basic-fonts    | 0:7.0-5.20231228.fc45 | noarch
pam                          | 0:1.7.2-4.fc45 | x86_64
pam-kwallet                  | 0:6.8.4-1.fc45 | x86_64
pam-libs                     | 0:1.7.2-4.fc45 | x86_64
pam-u2f                      | 0:1.4.0-8.fc45 | x86_64
pam_afs_session              | 0:2.6-26.fc45 | x86_64
pam_passwdqc                 | 0:2.0.3-10.fc45 | x86_64
pam_yubico                   | 0:2.27-11.fc45 | x86_64
pamu2fcfg                    | 0:1.4.0-8.fc45 | x86_64
pango                        | 0:1.58.3-1.fc45 | i686
pango                        | 0:1.58.3-1.fc45 | x86_64
pangomm2.48                  | 0:2.56.2-3.fc45 | x86_64
paps                         | 0:0.8.0-20.fc45 | x86_64
parted                       | 0:3.7.13-1.fc45 | x86_64
passim                       | 0:0.1.13-1.fc45 | x86_64
passim-libs                  | 0:0.1.13-1.fc45 | x86_64
passt                        | 0:0^20261204.ga39d958-1.fc45 | x86_64
passt-selinux                | 0:0^20261204.ga39d958-1.fc45 | noarch
passwdqc                     | 0:2.0.3-10.fc45 | x86_64
passwdqc-utils               | 0:2.0.3-10.fc45 | x86_64
pcaudiolib                   | 0:1.1-20.fc45 | x86_64
pciutils                     | 0:3.15.0-2.fc45 | x86_64
pciutils-libs                | 0:3.15.0-2.fc45 | x86_64
pcre2                        | 0:10.49-1.fc45 | i686
pcre2                        | 0:10.49-1.fc45 | x86_64
pcre2-syntax                 | 0:10.49-1.fc45 | noarch
pcre2-utf16                  | 0:10.49-1.fc45 | x86_64
pcre2-utf32                  | 0:10.49-1.fc45 | x86_64
pcsc-lite                    | 0:2.5.5-1.fc45 | x86_64
pcsc-lite-ccid               | 0:1.8.4-1.fc45 | x86_64
pcsc-lite-libs               | 0:2.5.5-1.fc45 | x86_64
pdfio                        | 0:1.6.5-1.fc45 | x86_64
perl-AutoLoader              | 0:5.74-527.fc45 | noarch
perl-B                       | 0:1.92-527.fc45 | x86_64
perl-base                    | 0:2.27-527.fc45 | noarch
perl-Carp                    | 0:1.54-527.fc45 | noarch
perl-Class-Struct            | 0:0.68-527.fc45 | noarch
perl-Clone                   | 0:0.51-1.fc45 | x86_64
perl-Compress-Raw-Bzip2      | 0:2.224-1.fc45 | x86_64
perl-Compress-Raw-Zlib       | 0:2.224-1.fc45 | x86_64
perl-constant                | 0:1.33-528.fc45 | noarch
perl-Data-Dump               | 0:1.26-1.fc45 | noarch
perl-Data-Dumper             | 0:2.192-528.fc45 | x86_64
perl-Digest                  | 0:1.20-527.fc45 | noarch
perl-Digest-HMAC             | 0:1.05-5.fc45 | noarch
perl-Digest-MD5              | 0:2.59-527.fc45 | x86_64
perl-Digest-SHA              | 1:6.04-528.fc45 | x86_64
perl-DynaLoader              | 0:1.57-527.fc45 | x86_64
perl-Encode                  | 4:3.24-527.fc45 | x86_64
perl-Encode-Locale           | 0:1.05-34.fc45 | noarch
perl-Errno                   | 0:1.39-527.fc45 | x86_64
perl-Exporter                | 0:5.79-527.fc45 | noarch
perl-Fcntl                   | 0:1.20-527.fc45 | x86_64
perl-File-Basename           | 0:2.86-527.fc45 | noarch
perl-File-Copy               | 0:2.43-527.fc45 | noarch
perl-File-Listing            | 0:6.16-8.fc45 | noarch
perl-File-Path               | 0:2.23-1.fc45 | noarch
perl-File-Slurper            | 0:0.014-10.fc45 | noarch
perl-File-stat               | 0:1.15-527.fc45 | noarch
perl-File-Temp               | 1:0.231.200-527.fc45 | noarch
perl-FileHandle              | 0:2.05-527.fc45 | noarch
perl-Getopt-Long             | 1:2.58-527.fc45 | noarch
perl-Getopt-Std              | 0:1.15-527.fc45 | noarch
perl-HTML-Parser             | 0:3.87-1.fc45 | x86_64
perl-HTML-Tagset             | 0:3.24-6.fc45 | noarch
perl-HTTP-Cookies            | 0:6.12-1.fc45 | noarch
perl-HTTP-Date               | 0:6.08-2.fc45 | noarch
perl-HTTP-Message            | 0:7.04-1.fc45 | noarch
perl-HTTP-Negotiate          | 0:6.01-43.fc45 | noarch
perl-HTTP-Tiny               | 0:0.096-528.fc45 | noarch
perl-I18N-Langinfo           | 0:0.24-527.fc45 | x86_64
perl-if                      | 0:0.61.000-527.fc45 | noarch
perl-interpreter             | 4:5.44.0-527.fc45 | x86_64
perl-IO                      | 0:1.56-527.fc45 | x86_64
perl-IO-Compress             | 0:2.224-1.fc45 | noarch
perl-IO-Compress-Brotli      | 0:0.023000-1.fc45 | x86_64
perl-IO-HTML                 | 0:1.004-17.fc45 | noarch
perl-IO-Socket-IP            | 0:0.44-527.fc45 | noarch
perl-IO-Socket-SSL           | 0:2.099-2.fc45 | noarch
perl-IPC-Open3               | 0:1.24-527.fc45 | noarch
perl-libnet                  | 0:3.18-1.fc45 | noarch
perl-libs                    | 4:5.44.0-527.fc45 | x86_64
perl-libwww-perl             | 0:6.83-2.fc45 | noarch
perl-locale                  | 0:1.13-527.fc45 | noarch
perl-LWP-MediaTypes          | 0:6.05-1.fc45 | noarch
perl-MIME-Base32             | 0:1.303-26.fc45 | noarch
perl-MIME-Base64             | 0:3.16-527.fc45 | x86_64
perl-Module-Load             | 1:0.36-527.fc45 | noarch
perl-mro                     | 0:1.30-527.fc45 | x86_64
perl-NDBM_File               | 0:1.18-527.fc45 | x86_64
perl-Net-HTTP                | 0:6.24-3.fc45 | noarch
perl-Net-SSLeay              | 0:1.96-5.fc45 | x86_64
perl-NTLM                    | 0:1.09-43.fc45 | noarch
perl-overload                | 0:1.40-527.fc45 | noarch
perl-overloading             | 0:0.03-527.fc45 | noarch
perl-parent                  | 1:0.244-527.fc45 | noarch
perl-PathTools               | 0:3.95-527.fc45 | x86_64
perl-PerlIO-utf8_strict      | 0:0.010-14.fc45 | x86_64
perl-Pod-Escapes             | 1:1.07-527.fc45 | noarch
perl-Pod-Perldoc             | 0:3.28.01-527.fc45 | noarch
perl-Pod-Simple              | 1:3.48-527.fc45 | noarch
perl-Pod-Usage               | 4:2.05-527.fc45 | noarch
perl-podlators               | 1:6.1.1-1.fc45 | noarch
perl-POSIX                   | 0:2.26-527.fc45 | x86_64
perl-Scalar-List-Utils       | 5:1.70-527.fc45 | x86_64
perl-SelectSaver             | 0:1.03-527.fc45 | noarch
perl-Socket                  | 4:2.043-1.fc45 | x86_64
perl-Storable                | 1:3.41-527.fc45 | x86_64
perl-subs                    | 0:1.04-527.fc45 | noarch
perl-Symbol                  | 0:1.09-527.fc45 | noarch
perl-Term-ANSIColor          | 0:5.01-527.fc45 | noarch
perl-Term-Cap                | 0:1.18-527.fc45 | noarch
perl-Term-ReadLine           | 0:1.17-527.fc45 | noarch
perl-Text-ParseWords         | 0:3.31-527.fc45 | noarch
perl-Text-Tabs+Wrap          | 0:2024.001-527.fc45 | noarch
perl-Time-HiRes              | 4:1.9780-527.fc45 | x86_64
perl-Time-Local              | 2:1.350-527.fc45 | noarch
perl-TimeDate                | 1:2.38-1.fc45 | noarch
perl-Try-Tiny                | 0:0.32-5.fc45 | noarch
perl-Unicode-Normalize       | 0:1.32-527.fc45 | x86_64
perl-URI                     | 0:5.40-1.fc45 | noarch
perl-vars                    | 0:1.05-527.fc45 | noarch
perl-WWW-RobotRules          | 0:6.03-3.fc45 | noarch
phonon-backend-vlc-common    | 0:0.12.0-9.fc45 | noarch
phonon-common                | 0:4.12.0-12.fc45 | noarch
phonon-qt6                   | 0:4.12.0-12.fc45 | x86_64
phonon-qt6-backend-vlc       | 0:0.12.0-9.fc45 | x86_64
pinentry                     | 0:1.3.3-2.fc45 | x86_64
pinentry-qt                  | 0:1.3.3-2.fc45 | x86_64
pinfo                        | 0:0.6.13-11.fc45 | x86_64
pipewire                     | 0:1.6.12-1.fc45 | x86_64
pipewire-alsa                | 0:1.6.12-1.fc45 | x86_64
pipewire-gstreamer           | 0:1.6.12-1.fc45 | x86_64
pipewire-jack-audio-connection-kit | 0:1.6.12-1.fc45 | x86_64
pipewire-jack-audio-connection-kit-libs | 0:1.6.12-1.fc45 | x86_64
pipewire-libs                | 0:1.6.12-1.fc45 | i686
pipewire-libs                | 0:1.6.12-1.fc45 | x86_64
pipewire-module-filter-chain-lv2 | 0:1.6.12-1.fc45 | x86_64
pipewire-module-filter-chain-sofa | 0:1.6.12-1.fc45 | x86_64
pipewire-plugin-libcamera    | 0:1.6.12-1.fc45 | x86_64
pipewire-pulseaudio          | 0:1.6.12-1.fc45 | x86_64
pipewire-utils               | 0:1.6.12-1.fc45 | x86_64
pixman                       | 0:0.46.2-4.fc45 | i686
pixman                       | 0:0.46.2-4.fc45 | x86_64
pkcs11-helper                | 0:1.30.0-8.fc45 | x86_64
pkcs11-provider              | 0:1.3.0-1.fc45 | x86_64
pkgconf                      | 0:2.5.1-2.fc45 | x86_64
pkgconf-m4                   | 0:2.5.1-2.fc45 | noarch
pkgconf-pkg-config           | 0:2.5.1-2.fc45 | x86_64
plasma-activities            | 0:6.8.4-1.fc45 | x86_64
plasma-activities-stats      | 0:6.8.4-1.fc45 | x86_64
plasma-breeze                | 0:6.8.4-1.fc45 | x86_64
plasma-breeze-common         | 0:6.8.4-1.fc45 | noarch
plasma-breeze-qt6            | 0:6.8.4-1.fc45 | x86_64
plasma-browser-integration   | 0:6.8.4-1.fc45 | x86_64
plasma-desktop               | 0:6.8.4-2.fc45 | x86_64
plasma-desktop-doc           | 0:6.8.4-2.fc45 | noarch
plasma-disks                 | 0:6.8.4-1.fc45 | x86_64
plasma-integration           | 0:6.8.4-2.fc45 | x86_64
plasma-keyboard              | 1:6.8.4-2.fc45 | x86_64
plasma-login-manager         | 0:6.8.4-2.fc45 | x86_64
plasma-lookandfeel-fedora    | 0:6.8.4-2.fc45 | noarch
plasma-milou                 | 0:6.8.4-2.fc45 | x86_64
plasma-nm                    | 0:6.8.4-2.fc45 | x86_64
plasma-nm-openconnect        | 0:6.8.4-2.fc45 | x86_64
plasma-nm-openvpn            | 0:6.8.4-2.fc45 | x86_64
plasma-oxygen                | 0:6.8.4-2.fc45 | x86_64
plasma-oxygen-qt6            | 0:6.8.4-2.fc45 | x86_64
plasma-pa                    | 0:6.8.4-2.fc45 | x86_64
plasma-print-manager         | 0:6.8.4-3.fc45 | x86_64
plasma-print-manager-libs    | 0:6.8.4-3.fc45 | x86_64
plasma-systemmonitor         | 0:6.8.4-2.fc45 | x86_64
plasma-systemsettings        | 0:6.8.4-2.fc45 | x86_64
plasma-thunderbolt           | 0:6.8.4-1.fc45 | x86_64
plasma-union                 | 0:6.8.4-2.fc45 | x86_64
plasma-vault                 | 0:6.8.4-1.fc45 | x86_64
plasma-workspace             | 0:6.8.4-2.fc45 | x86_64
plasma-workspace-common      | 0:6.8.4-2.fc45 | x86_64
plasma-workspace-libs        | 0:6.8.4-2.fc45 | x86_64
plasma-workspace-wallpapers  | 0:6.8.4-1.fc45 | noarch
plasma5support               | 0:6.8.4-2.fc45 | x86_64
plutosvg                     | 0:0.0.8-3.fc45 | x86_64
plutovg                      | 0:1.3.3-2.fc45 | x86_64
plymouth                     | 0:26.134.222-6.fc45 | x86_64
plymouth-core-libs           | 0:26.134.222-6.fc45 | x86_64
plymouth-graphics-libs       | 0:26.134.222-6.fc45 | x86_64
plymouth-plugin-label        | 0:26.134.222-6.fc45 | x86_64
plymouth-plugin-two-step     | 0:26.134.222-6.fc45 | x86_64
plymouth-scripts             | 0:26.134.222-6.fc45 | x86_64
plymouth-system-theme        | 0:26.134.222-6.fc45 | x86_64
plymouth-theme-spinner       | 0:26.134.222-6.fc45 | x86_64
podman                       | 5:6.2.1-1.fc45 | x86_64
podman-machine               | 5:6.2.1-1.fc45 | x86_64
podman-sequoia               | 0:0.3.2-4.fc45 | x86_64
podman-tui                   | 0:2.0.0-1.fc45 | x86_64
policycoreutils              | 0:3.11-2.fc45 | x86_64
policycoreutils-python-utils | 0:3.11-2.fc45 | noarch
polkit                       | 0:127-5.fc45 | x86_64
polkit-kde                   | 0:6.8.4-1.fc45 | x86_64
polkit-libs                  | 0:127-5.fc45 | x86_64
polkit-qt6-1                 | 0:0.201.1-2.fc45 | x86_64
poly2tri                     | 0:0.0^20130501hg26242d0aa7b8-8.fc45 | x86_64
poppler                      | 0:26.08.0-2.fc45 | x86_64
poppler-data                 | 0:0.4.11-12.fc45 | noarch
poppler-qt6                  | 0:26.08.0-2.fc45 | x86_64
poppler-utils                | 0:26.08.0-2.fc45 | x86_64
popt                         | 0:1.19-11.fc45 | x86_64
portaudio                    | 0:19.7.0-4.fc45 | x86_64
powerdevil                   | 0:6.8.4-2.fc45 | x86_64
powerstat                    | 0:0.04.05-4.fc45 | x86_64
ppp                          | 0:2.5.3-4.fc45 | x86_64
prefixdevname                | 0:0.2.0-9.fc45 | x86_64
printer-driver-brlaser       | 0:6.2.8-2.fc45 | x86_64
procps-ng                    | 0:4.0.6-2.fc45 | x86_64
protobuf                     | 0:33.5-7.fc45 | x86_64
protobuf-cpp                 | 0:6.33.5-7.fc45 | x86_64
protobuf3-c                  | 0:1.5.2-52.fc45 | x86_64
psmisc                       | 0:23.7-9.fc45 | x86_64
ptouch-driver                | 0:1.7.1-5.fc45 | x86_64
publicsuffix-list-dafsa      | 0:20261213-1.fc45 | noarch
pugixml                      | 0:1.16-2.fc45 | x86_64
pulseaudio-libs              | 0:17.0-11.fc45 | i686
pulseaudio-libs              | 0:17.0-11.fc45 | x86_64
pulseaudio-libs-glib2        | 0:17.0-11.fc45 | x86_64
pulseaudio-qt-qt6            | 0:1.8.1-2.fc45 | x86_64
pulseaudio-utils             | 0:17.0-11.fc45 | x86_64
python-pip-wheel             | 0:26.1.2-5.fc45 | noarch
python-unversioned-command   | 0:3.15.3-1.fc45 | noarch
python3                      | 0:3.15.3-1.fc45 | x86_64
python3-annotated-types      | 0:0.8.0-1.fc45 | noarch
python3-anyio                | 0:4.16.0-1.fc45 | noarch
python3-argcomplete          | 0:3.6.3-7.fc45 | noarch
python3-attrs                | 0:26.1.0-4.fc45 | noarch
python3-audit                | 0:4.2.2-2.fc45 | x86_64
python3-beautifulsoup4       | 0:4.15.0-2.fc45 | noarch
python3-boto3                | 0:1.44.4-1.fc45 | noarch
python3-botocore             | 0:1.44.4-1.fc45 | noarch
python3-brlapi               | 0:0.8.8-9.fc45 | x86_64
python3-cairo                | 0:1.28.0-8.fc45 | x86_64
python3-certifi              | 0:2026.01.04-3.fc45 | noarch
python3-cffi                 | 0:2.1.1-1.fc45 | x86_64
python3-charset-normalizer   | 0:3.4.9-2.fc45 | noarch
python3-click                | 1:8.4.2-1.fc45 | noarch
python3-configobj            | 0:5.0.9-11.fc45 | noarch
python3-crcmod               | 0:1.7-23.fc45 | x86_64
python3-cryptography         | 0:50.0.0-1.fc45 | x86_64
python3-cups                 | 0:2.0.4-12.fc45 | x86_64
python3-dasbus               | 0:1.7-16.fc45 | noarch
python3-dateutil             | 1:2.9.0.post0-15.fc45 | noarch
python3-dbus                 | 0:1.5.1-1.fc45 | x86_64
python3-distro               | 0:1.9.0-13.fc45 | noarch
python3-enchant              | 0:3.3.0-4.fc45 | noarch
python3-evdev                | 0:1.9.3-4.fc45 | x86_64
python3-fido2                | 0:2.2.1-2.fc45 | noarch
python3-file-magic           | 0:5.48-3.fc45 | noarch
python3-filelock             | 0:3.20.3-4.fc45 | noarch
python3-firewall             | 0:2.5.2-1.fc45 | noarch
python3-gbinder              | 0:1.3.0-5.fc45 | x86_64
python3-gobject              | 0:3.58.1-6.fc45 | x86_64
python3-gobject-base         | 0:3.58.1-6.fc45 | x86_64
python3-h11                  | 0:0.16.0-8.fc45 | noarch
python3-hid                  | 0:1.0.6-11.fc45 | noarch
python3-html2text            | 0:2025.4.15-8.fc45 | noarch
python3-html5lib             | 1:1.1-39.fc45 | noarch
python3-httpcore             | 0:1.0.9-9.fc45 | noarch
python3-httpx                | 0:0.28.1-14.fc45 | noarch
python3-ibus                 | 0:1.5.35-2.fc45 | x86_64
python3-icoextract           | 0:0.2.0-4.fc45 | noarch
python3-idna                 | 0:3.18-2.fc45 | noarch
python3-jaraco-classes       | 0:3.4.0-13.fc45 | noarch
python3-jaraco-context       | 0:6.1.0-5.fc45 | noarch
python3-jaraco-functools     | 0:4.6.0-1.fc45 | noarch
python3-jeepney              | 0:0.9.0-10.fc45 | noarch
python3-jinja2               | 0:3.1.6-10.fc45 | noarch
python3-jmespath             | 0:1.0.1-16.fc45 | noarch
python3-jsonschema           | 0:4.26.0-10.fc45 | noarch
python3-jsonschema-specifications | 0:2025.9.1-4.fc45 | noarch
python3-keyring              | 0:25.7.0-9.fc45 | noarch
python3-keyring+completion   | 0:25.7.0-9.fc45 | noarch
python3-langtable            | 0:0.0.72-1.fc45 | noarch
python3-libevdev             | 0:0.13.1-4.fc45 | noarch
python3-libs                 | 0:3.15.3-1.fc45 | x86_64
python3-libselinux           | 0:3.11-5.fc45 | x86_64
python3-libsemanage          | 0:3.11-4.fc45 | x86_64
python3-libvirt              | 0:12.6.0-1.fc45 | x86_64
python3-libxml2              | 0:2.15.4-1.fc45 | x86_64
python3-linux-procfs         | 0:0.7.4-6.fc45 | noarch
python3-louis                | 0:3.33.0-9.fc45 | noarch
python3-lxml                 | 0:6.1.1-7.fc45 | x86_64
python3-markupsafe           | 0:3.0.2-10.fc45 | x86_64
python3-moddb                | 0:0.12.0-9.fc45 | noarch
python3-more-itertools       | 0:11.1.0-2.fc45 | noarch
python3-nftables             | 1:1.1.6-4.fc45 | noarch
python3-olefile              | 0:0.47-15.fc45 | noarch
python3-packaging            | 0:26.2-4.fc45 | noarch
python3-pefile               | 0:2024.8.26-9.fc45 | noarch
python3-perf                 | 0:7.3.9-300.fc45 | x86_64
python3-pexpect              | 0:4.9.0-19.fc45 | noarch
python3-pillow               | 0:12.3.0-8.fc45 | x86_64
python3-pip                  | 0:26.1.2-5.fc45 | noarch
python3-policycoreutils      | 0:3.11-2.fc45 | noarch
python3-progressbar2         | 0:4.5.0-8.fc45 | noarch
python3-pskc                 | 0:1.4-3.fc45 | noarch
python3-psutil               | 0:7.2.2-10.fc45 | x86_64
python3-ptyprocess           | 0:0.7.0-17.fc45 | noarch
python3-pyatspi              | 0:2.58.2-6.fc45 | noarch
python3-pyaudio              | 0:0.2.13-14.fc45 | x86_64
python3-pyclip               | 0:0.7.0-17.fc45 | noarch
python3-pycparser            | 0:3.00-4.fc45 | noarch
python3-pydantic             | 0:2.13.5-4.fc45 | noarch
python3-pydantic-core        | 0:2.46.5-8.fc45 | x86_64
python3-pygdbmi              | 0:0.11.0.0-14.fc45 | noarch
python3-pyinotify            | 0:0.9.6-6.fc45 | noarch
python3-pypresence           | 0:4.3.0-15.fc45 | noarch
python3-pyscard              | 0:2.2.2-10.fc45 | x86_64
python3-pysocks              | 0:1.7.1-35.fc45 | noarch
python3-pyudev               | 0:0.24.4-5.fc45 | noarch
python3-pyxdg                | 0:0.28-4.fc45 | noarch
python3-pyyaml               | 0:6.0.3-6.fc45 | x86_64
python3-rapidfuzz            | 0:3.14.5-4.fc45 | x86_64
python3-referencing          | 0:0.37.0-4.fc45 | noarch
python3-regex                | 0:2026.9.10-1.fc45 | x86_64
python3-requests             | 0:2.34.2-2.fc45 | noarch
python3-requests-file        | 0:3.0.0-4.fc45 | noarch
python3-rpds-py              | 0:2026.6.3-6.fc45 | x86_64
python3-rpm                  | 0:6.1.0-1.fc45 | x86_64
python3-s3transfer           | 0:0.19.3-1.fc45 | noarch
python3-secretstorage        | 0:3.5.0-4.fc45 | noarch
python3-sentry-sdk           | 0:2.48.0-6.fc45 | noarch
python3-setools              | 0:4.7.1-1.fc45 | x86_64
python3-setproctitle         | 0:1.3.8-1.fc45 | x86_64
python3-setuptools           | 0:83.0.0-2.fc45 | noarch
python3-shtab                | 0:1.8.0-3.fc45 | noarch
python3-six                  | 0:1.17.0-10.fc45 | noarch
python3-soupsieve            | 0:4.1.5-1.fc45 | noarch
python3-speechd              | 0:0.12.1-9.fc45 | x86_64
python3-tkinter              | 0:3.15.3-1.fc45 | x86_64
python3-tldextract           | 0:5.4.0-1.fc45 | noarch
python3-typing-extensions    | 0:4.16.0-4.fc45 | noarch
python3-typing-inspection    | 0:0.4.5-2.fc45 | noarch
python3-urllib3              | 0:2.8.1-1.fc45 | noarch
python3-urllib3+socks        | 0:2.8.1-1.fc45 | noarch
python3-utils                | 0:3.9.1-5.fc45 | noarch
python3-vdf                  | 0:3.4-26.fc45 | noarch
python3-webencodings         | 0:0.5.1-35.fc45 | noarch
python3-xapps-overrides      | 0:3.4.5-1.fc45 | x86_64
python3-xlib                 | 0:0.33-20.fc45 | noarch
python3-yubikey-manager      | 0:5.9.2-2.20260630git60ab055.fc45 | noarch
pyzy                         | 0:0.1.0-38.fc45 | x86_64
pyzy-db-android              | 0:0.1.0-38.fc45 | noarch
```

</details>

<details>
<summary>Fedora Project · Q–S (301)</summary>

```text
qaccessibilityclient-qt6     | 0:0.6.0-6.fc45 | x86_64
qatlib                       | 0:26.08.0-1.fc45 | x86_64
qatzip-libs                  | 0:2.0.0-1.fc45 | x86_64
qca-qt6                      | 0:2.3.12-1.fc45 | x86_64
qca-qt6-ossl                 | 0:2.3.12-1.fc45 | x86_64
qcom-wwan-firmware           | 0:20261124-1.fc45 | noarch
qcoro-qt6                    | 0:0.12.0-8.fc45 | x86_64
qemu                         | 2:11.1.3-1.fc45 | x86_64
qemu-audio-alsa              | 2:11.1.3-1.fc45 | x86_64
qemu-audio-dbus              | 2:11.1.3-1.fc45 | x86_64
qemu-audio-jack              | 2:11.1.3-1.fc45 | x86_64
qemu-audio-oss               | 2:11.1.3-1.fc45 | x86_64
qemu-audio-pa                | 2:11.1.3-1.fc45 | x86_64
qemu-audio-pipewire          | 2:11.1.3-1.fc45 | x86_64
qemu-audio-sdl               | 2:11.1.3-1.fc45 | x86_64
qemu-audio-spice             | 2:11.1.3-1.fc45 | x86_64
qemu-block-blkio             | 2:11.1.3-1.fc45 | x86_64
qemu-block-curl              | 2:11.1.3-1.fc45 | x86_64
qemu-block-dmg               | 2:11.1.3-1.fc45 | x86_64
qemu-block-iscsi             | 2:11.1.3-1.fc45 | x86_64
qemu-block-nfs               | 2:11.1.3-1.fc45 | x86_64
qemu-block-rbd               | 2:11.1.3-1.fc45 | x86_64
qemu-block-ssh               | 2:11.1.3-1.fc45 | x86_64
qemu-char-baum               | 2:11.1.3-1.fc45 | x86_64
qemu-char-spice              | 2:11.1.3-1.fc45 | x86_64
qemu-common                  | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-qxl      | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-vhost-user-gpu | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-virtio-gpu | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-virtio-gpu-ccw | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-virtio-gpu-gl | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-virtio-gpu-pci | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-virtio-gpu-pci-gl | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-virtio-gpu-pci-rutabaga | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-virtio-gpu-rutabaga | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-virtio-vga | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-virtio-vga-gl | 2:11.1.3-1.fc45 | x86_64
qemu-device-display-virtio-vga-rutabaga | 2:11.1.3-1.fc45 | x86_64
qemu-device-uefi-vars        | 2:11.1.3-1.fc45 | x86_64
qemu-device-usb-host         | 2:11.1.3-1.fc45 | x86_64
qemu-device-usb-redirect     | 2:11.1.3-1.fc45 | x86_64
qemu-device-usb-smartcard    | 2:11.1.3-1.fc45 | x86_64
qemu-guest-agent             | 2:11.1.3-1.fc45 | x86_64
qemu-img                     | 2:11.1.3-1.fc45 | x86_64
qemu-kvm                     | 2:11.1.3-1.fc45 | x86_64
qemu-kvm-core                | 2:11.1.3-1.fc45 | x86_64
qemu-pr-helper               | 2:11.1.3-1.fc45 | x86_64
qemu-system-aarch64          | 2:11.1.3-1.fc45 | x86_64
qemu-system-aarch64-core     | 2:11.1.3-1.fc45 | x86_64
qemu-system-alpha            | 2:11.1.3-1.fc45 | x86_64
qemu-system-alpha-core       | 2:11.1.3-1.fc45 | x86_64
qemu-system-arm              | 2:11.1.3-1.fc45 | x86_64
qemu-system-arm-core         | 2:11.1.3-1.fc45 | x86_64
qemu-system-avr              | 2:11.1.3-1.fc45 | x86_64
qemu-system-avr-core         | 2:11.1.3-1.fc45 | x86_64
qemu-system-hexagon          | 2:11.1.3-1.fc45 | x86_64
qemu-system-hexagon-core     | 2:11.1.3-1.fc45 | x86_64
qemu-system-loongarch64      | 2:11.1.3-1.fc45 | x86_64
qemu-system-loongarch64-core | 2:11.1.3-1.fc45 | x86_64
qemu-system-m68k             | 2:11.1.3-1.fc45 | x86_64
qemu-system-m68k-core        | 2:11.1.3-1.fc45 | x86_64
qemu-system-microblaze       | 2:11.1.3-1.fc45 | x86_64
qemu-system-microblaze-core  | 2:11.1.3-1.fc45 | x86_64
qemu-system-mips             | 2:11.1.3-1.fc45 | x86_64
qemu-system-mips-core        | 2:11.1.3-1.fc45 | x86_64
qemu-system-or1k             | 2:11.1.3-1.fc45 | x86_64
qemu-system-or1k-core        | 2:11.1.3-1.fc45 | x86_64
qemu-system-ppc              | 2:11.1.3-1.fc45 | x86_64
qemu-system-ppc-core         | 2:11.1.3-1.fc45 | x86_64
qemu-system-riscv            | 2:11.1.3-1.fc45 | x86_64
qemu-system-riscv-core       | 2:11.1.3-1.fc45 | x86_64
qemu-system-rx               | 2:11.1.3-1.fc45 | x86_64
qemu-system-rx-core          | 2:11.1.3-1.fc45 | x86_64
qemu-system-s390x            | 2:11.1.3-1.fc45 | x86_64
qemu-system-s390x-core       | 2:11.1.3-1.fc45 | x86_64
qemu-system-sh4              | 2:11.1.3-1.fc45 | x86_64
qemu-system-sh4-core         | 2:11.1.3-1.fc45 | x86_64
qemu-system-sparc            | 2:11.1.3-1.fc45 | x86_64
qemu-system-sparc-core       | 2:11.1.3-1.fc45 | x86_64
qemu-system-tricore          | 2:11.1.3-1.fc45 | x86_64
qemu-system-tricore-core     | 2:11.1.3-1.fc45 | x86_64
qemu-system-x86              | 2:11.1.3-1.fc45 | x86_64
qemu-system-x86-core         | 2:11.1.3-1.fc45 | x86_64
qemu-system-xtensa           | 2:11.1.3-1.fc45 | x86_64
qemu-system-xtensa-core      | 2:11.1.3-1.fc45 | x86_64
qemu-tools                   | 2:11.1.3-1.fc45 | x86_64
qemu-ui-curses               | 2:11.1.3-1.fc45 | x86_64
qemu-ui-egl-headless         | 2:11.1.3-1.fc45 | x86_64
qemu-ui-gtk                  | 2:11.1.3-1.fc45 | x86_64
qemu-ui-opengl               | 2:11.1.3-1.fc45 | x86_64
qemu-ui-sdl                  | 2:11.1.3-1.fc45 | x86_64
qemu-ui-spice-app            | 2:11.1.3-1.fc45 | x86_64
qemu-ui-spice-core           | 2:11.1.3-1.fc45 | x86_64
qemu-user                    | 2:11.1.3-1.fc45 | x86_64
qemu-user-static-aarch64     | 2:11.1.3-1.fc45 | x86_64
qqc2-breeze-style            | 0:6.8.4-2.fc45 | x86_64
qrencode-libs                | 0:4.1.1-13.fc45 | x86_64
qt6-filesystem               | 0:6.12.1-1.fc45 | x86_64
qt6-qt5compat                | 0:6.12.1-1.fc45 | x86_64
qt6-qtbase                   | 0:6.12.1-1.fc45 | x86_64
qt6-qtbase-common            | 0:6.12.1-1.fc45 | noarch
qt6-qtbase-gui               | 0:6.12.1-1.fc45 | x86_64
qt6-qtbase-mysql             | 0:6.12.1-1.fc45 | x86_64
qt6-qtconnectivity           | 0:6.12.1-1.fc45 | x86_64
qt6-qtdeclarative            | 0:6.12.1-1.fc45 | x86_64
qt6-qtgraphs                 | 0:6.12.1-1.fc45 | x86_64
qt6-qtimageformats           | 0:6.12.1-2.fc45 | x86_64
qt6-qtlocation               | 0:6.12.1-1.fc45 | x86_64
qt6-qtmultimedia             | 0:6.12.1-1.fc45 | x86_64
qt6-qtpdf                    | 0:6.140.1-1.fc45 | x86_64
qt6-qtpositioning            | 0:6.12.1-1.fc45 | x86_64
qt6-qtquick3d                | 0:6.12.1-1.fc45 | x86_64
qt6-qtquicktimeline          | 0:6.12.1-1.fc45 | x86_64
qt6-qtserialport             | 0:6.12.1-1.fc45 | x86_64
qt6-qtshadertools            | 0:6.12.1-1.fc45 | x86_64
qt6-qtspeech                 | 0:6.12.1-1.fc45 | x86_64
qt6-qtspeech-flite           | 0:6.12.1-1.fc45 | x86_64
qt6-qtspeech-speechd         | 0:6.12.1-1.fc45 | x86_64
qt6-qtsvg                    | 0:6.12.1-1.fc45 | x86_64
qt6-qttools                  | 0:6.12.1-1.fc45 | x86_64
qt6-qttools-common           | 0:6.12.1-1.fc45 | noarch
qt6-qttranslations           | 0:6.12.1-1.fc45 | noarch
qt6-qtvirtualkeyboard        | 0:6.12.1-1.fc45 | x86_64
qt6-qtwayland                | 0:6.12.1-1.fc45 | x86_64
qt6-qtwebchannel             | 0:6.12.1-1.fc45 | x86_64
qt6-qtwebengine              | 0:6.140.1-1.fc45 | x86_64
qt6-qtwebsockets             | 0:6.12.1-1.fc45 | x86_64
qt6-qtwebview                | 0:6.12.1-1.fc45 | x86_64
qtkeychain-qt6               | 0:0.17.0-1.fc45 | x86_64
quota                        | 1:4.11-4.fc45 | x86_64
quota-nls                    | 1:4.11-4.fc45 | noarch
ramalama                     | 0:0.26.0-1.fc45 | noarch
rav1e-libs                   | 0:0.8.1-4.fc45 | i686
rav1e-libs                   | 0:0.8.1-4.fc45 | x86_64
rclone                       | 0:1.76.1-6.fc45 | x86_64
rdma-core-common             | 0:64.0-3.fc45 | noarch
re2                          | 2:20261208-1.fc45 | x86_64
readline                     | 0:8.3-6.fc45 | i686
readline                     | 0:8.3-6.fc45 | x86_64
realmd                       | 0:0.17.1-21.fc45 | x86_64
realtek-firmware             | 0:20261124-1.fc45 | noarch
redhat-menus                 | 0:12.0.2-42.fc45 | noarch
redhat-systemd-presets       | 0:102-4.fc45 | noarch
redhat-systemd-presets-common | 0:102-4.fc45 | noarch
redhat-systemd-presets-desktop | 0:102-4.fc45 | noarch
redhat-systemd-presets-desktop-atomic | 0:102-4.fc45 | noarch
restic                       | 0:0.19.1-1.fc45 | x86_64
rit-meera-new-fonts          | 0:1.6.2-6.fc45 | noarch
rit-rachana-fonts            | 0:1.5.2-6.fc45 | noarch
rocm-clinfo                  | 0:7.2.2-4.fc45 | x86_64
rocm-comgr                   | 0:22-15.rocm7.2.1.fc45 | x86_64
rocm-filesystem              | 0:7.2.0-8.fc45 | noarch
rocm-opencl                  | 0:7.2.2-4.fc45 | x86_64
rocm-runtime                 | 0:7.2.1-4.fc45 | x86_64
rocm-smi                     | 0:7.2.1-4.fc45 | x86_64
rootfiles                    | 0:9.0-8.fc45 | noarch
rpcbind                      | 0:1.3.1-0.fc45 | x86_64
rpm                          | 0:6.1.0-1.fc45 | x86_64
rpm-build-libs               | 0:6.1.0-1.fc45 | x86_64
rpm-libs                     | 0:6.1.0-1.fc45 | x86_64
rpm-ostree                   | 0:2026.3-2.fc45 | x86_64
rpm-ostree-libs              | 0:2026.3-2.fc45 | x86_64
rpm-plugin-audit             | 0:6.1.0-1.fc45 | x86_64
rpm-plugin-selinux           | 0:6.1.0-1.fc45 | x86_64
rpm-sequoia                  | 0:1.10.3-2.fc45 | x86_64
rpm-sign-libs                | 0:6.1.0-1.fc45 | x86_64
rsync                        | 0:3.5.2-2.fc45 | x86_64
rtkit                        | 0:0.14-2.fc45 | x86_64
rubberband-libs              | 0:4.0.0-6.fc45 | x86_64
rutabaga-gfx-ffi             | 0:0.1.3-6.fc45 | x86_64
samba                        | 2:4.25.3-1.fc45 | x86_64
samba-client                 | 2:4.25.3-1.fc45 | x86_64
samba-client-libs            | 2:4.25.3-1.fc45 | x86_64
samba-common                 | 2:4.25.3-1.fc45 | noarch
samba-common-tools           | 2:4.25.3-1.fc45 | x86_64
samba-core-libs              | 2:4.25.3-1.fc45 | x86_64
samba-dcerpc                 | 2:4.25.3-1.fc45 | x86_64
samba-ldb-ldap-modules       | 2:4.25.3-1.fc45 | x86_64
samba-libs                   | 2:4.25.3-1.fc45 | x86_64
samba-ndr-libs               | 2:4.25.3-1.fc45 | x86_64
samba-usershares             | 2:4.25.3-1.fc45 | noarch
sane-airscan                 | 0:0.99.38-1.fc45 | x86_64
sane-backends                | 0:1.4.0-9.fc45 | x86_64
sane-backends-drivers-cameras | 0:1.4.0-9.fc45 | x86_64
sane-backends-drivers-scanners | 0:1.4.0-9.fc45 | x86_64
sane-backends-libs           | 0:1.4.0-9.fc45 | x86_64
sbsigntools                  | 0:0.9.5-17.fc45 | x86_64
scrub                        | 0:2.6.1-13.fc45 | x86_64
sdbus-cpp                    | 0:2.3.1-3.fc45 | x86_64
sdl2-compat                  | 0:2.32.76-1.fc45 | x86_64
SDL2_image                   | 0:2.8.12-2.fc45 | x86_64
SDL3                         | 0:3.4.22-1.fc45 | i686
SDL3                         | 0:3.4.22-1.fc45 | x86_64
SDL3_image                   | 0:3.4.8-1.fc45 | x86_64
SDL3_ttf                     | 0:3.2.2-5.fc45 | x86_64
seabios-bin                  | 0:1.17.0-17.fc45 | noarch
seavgabios-bin               | 0:1.17.0-17.fc45 | noarch
sed                          | 0:4.10-2.fc45 | x86_64
selinux-policy               | 0:45.33-1.fc45 | noarch
selinux-policy-targeted      | 0:45.33-1.fc45 | noarch
serd                         | 0:0.32.10-2.fc45 | x86_64
setup                        | 0:2.15.1-2.fc45 | noarch
setxkbmap                    | 0:1.3.5-7.fc45 | x86_64
sgml-common                  | 0:0.6.3-70.fc45 | noarch
shadow-utils                 | 2:4.20.5-1.fc45 | x86_64
shadow-utils-subid           | 2:4.20.5-1.fc45 | x86_64
shared-mime-info             | 0:2.5.1-3.fc45 | x86_64
shim-ia32                    | 0:16.1-7 | x86_64
shim-x64                     | 0:16.1-7 | x86_64
signon                       | 0:8.60^20240205.c8ad982-6.fc45 | x86_64
signon-kwallet-extension     | 0:26.12.0-1.fc45 | x86_64
signon-plugin-oauth2         | 0:0.25^20231216.fab6988-8.fc45 | x86_64
signon-qt6                   | 0:8.60^20240205.c8ad982-6.fc45 | x86_64
signon-ui                    | 0:0.15^20240205.eef943f-7.fc45 | x86_64
sil-padauk-fonts             | 0:3.003-22.fc45 | noarch
simdutf                      | 0:7.2.1-3.fc44 | x86_64
skopeo                       | 1:1.25.1-2.fc45 | x86_64
slang                        | 0:2.3.3-10.fc45 | x86_64
SLOF                         | 0:20220719-11.git6b6c16b4.fc45 | noarch
smartmontools                | 1:7.5-11.fc45 | x86_64
smartmontools-selinux        | 1:7.5-11.fc45 | noarch
snapper                      | 0:0.13.0-5.fc45 | x86_64
snapper-libs                 | 0:0.13.0-5.fc45 | x86_64
snappy                       | 0:1.2.2-6.fc45 | i686
snappy                       | 0:1.2.2-6.fc45 | x86_64
socat                        | 0:1.8.1.3-1.fc45 | x86_64
solaar-udev                  | 0:1.1.20-2.fc45 | noarch
sord                         | 0:0.16.22-2.fc45 | x86_64
sos                          | 0:4.12.1-1.fc45 | noarch
sound-theme-freedesktop      | 0:0.8-34.fc45 | noarch
soundtouch                   | 0:2.4.0-4.fc45 | x86_64
source-foundry-hack-fonts    | 0:3.003-8.fc45 | noarch
source-highlight             | 0:3.1.9-28.fc45 | x86_64
soxr                         | 0:0.1.3-22.fc45 | i686
soxr                         | 0:0.1.3-22.fc45 | x86_64
spandsp                      | 0:0.0.6-23.fc45 | i686
spandsp                      | 0:0.0.6-23.fc45 | x86_64
spdlog                       | 0:1.17.0-3.fc45 | i686
spdlog                       | 0:1.17.0-3.fc45 | x86_64
spectacle                    | 1:6.8.4-2.fc45 | x86_64
speech-dispatcher            | 0:0.12.1-9.fc45 | x86_64
speech-dispatcher-espeak-ng  | 0:0.12.1-9.fc45 | x86_64
speech-dispatcher-libs       | 0:0.12.1-9.fc45 | x86_64
speech-dispatcher-utils      | 0:0.12.1-9.fc45 | x86_64
speex                        | 0:1.2.0-22.fc45 | i686
speex                        | 0:1.2.0-22.fc45 | x86_64
spice-glib                   | 0:0.43-5.fc45 | x86_64
spice-gtk3                   | 0:0.43-5.fc45 | x86_64
spice-server                 | 0:0.16.0-9.fc45 | x86_64
spice-vdagent                | 0:0.23.0-3.fc45 | x86_64
spice-webdavd                | 0:3.0-15.fc45 | x86_64
spirv-llvm-translator22      | 0:22.1.8-1.fc45 | x86_64
spirv-tools-libs             | 0:2026.4-1.fc45 | i686
spirv-tools-libs             | 0:2026.4-1.fc45 | x86_64
splix                        | 0:2.0.1-10.fc45 | x86_64
sqlite-libs                  | 0:3.54.1-2.fc45 | i686
sqlite-libs                  | 0:3.54.1-2.fc45 | x86_64
squashfs-tools               | 0:4.7.4-2.fc45 | x86_64
sratom                       | 0:0.6.22-2.fc45 | x86_64
srt-libs                     | 0:1.5.7-1.fc45 | x86_64
sso-mib-libs                 | 0:0.11.0-1.fc45 | x86_64
sssd-client                  | 0:2.13.2-2.fc45 | x86_64
sssd-common                  | 0:2.13.2-2.fc45 | x86_64
sssd-kcm                     | 0:2.13.2-2.fc45 | x86_64
sssd-krb5-common             | 0:2.13.2-2.fc45 | x86_64
sssd-nfs-idmap               | 0:2.13.2-2.fc45 | x86_64
startup-notification         | 0:0.12-45.fc45 | x86_64
steam-devices                | 0:1.0.0.101^git20260625.22ec85e-2.fc45 | noarch
stix-fonts                   | 0:2.13b171-11.fc45 | noarch
stoken-libs                  | 0:0.93-3.fc45 | x86_64
stress-ng                    | 0:0.22.02-1.fc45 | x86_64
sudo                         | 0:1.9.17-19.p2.fc45 | x86_64
supermin                     | 0:5.3.5-12.fc45 | x86_64
svt-av1-libs                 | 0:3.1.2-3.fc45 | i686
svt-av1-libs                 | 0:3.1.2-3.fc45 | x86_64
svt-vp9-libs                 | 0:0.3.0-18.fc45 | x86_64
swtpm                        | 0:0.10.2-1.fc45 | x86_64
swtpm-libs                   | 0:0.10.2-1.fc45 | x86_64
swtpm-selinux                | 0:0.10.2-1.fc45 | noarch
swtpm-tools                  | 0:0.10.2-1.fc45 | x86_64
symlinks                     | 0:1.7-15.fc45 | x86_64
syslinux                     | 0:6.04-0.38.fc45 | x86_64
syslinux-extlinux            | 0:6.04-0.38.fc45 | x86_64
syslinux-extlinux-nonlinux   | 0:6.04-0.38.fc45 | noarch
syslinux-nonlinux            | 0:6.04-0.38.fc45 | noarch
sysprof                      | 0:51.0-1.fc45 | x86_64
sysprof-cli                  | 0:51.0-1.fc45 | x86_64
system-config-printer-libs   | 0:1.5.18-21.fc45 | noarch
system-config-printer-udev   | 0:1.5.18-21.fc45 | x86_64
systemd                      | 0:262.2-1.fc45 | x86_64
systemd-container            | 0:262.2-1.fc45 | x86_64
systemd-import-keys          | 0:262.2-1.fc45 | x86_64
systemd-libs                 | 0:262.2-1.fc45 | i686
systemd-libs                 | 0:262.2-1.fc45 | x86_64
systemd-networkd             | 0:262.2-1.fc45 | x86_64
systemd-oomd-defaults        | 0:262.2-1.fc45 | noarch
systemd-pam                  | 0:262.2-1.fc45 | x86_64
systemd-resolved             | 0:262.2-1.fc45 | x86_64
systemd-shared               | 0:262.2-1.fc45 | x86_64
systemd-sysusers             | 0:262.2-1.fc45 | x86_64
systemd-udev                 | 0:262.2-1.fc45 | x86_64
```

</details>

<details>
<summary>Fedora Project · T–Z (216)</summary>

```text
taglib                       | 0:2.3.2-3.fc45 | x86_64
tar                          | 2:1.35-10.fc45 | x86_64
tbb                          | 0:2023.2.0-1.fc45 | x86_64
tcl                          | 1:9.0.4-1.fc45 | x86_64
tcpdump                      | 14:4.99.7-1.fc45 | x86_64
tesseract-common             | 0:5.5.5-1.fc45 | noarch
tesseract-devel              | 0:5.5.5-1.fc45 | x86_64
tesseract-langpack-ces       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-chi_sim   | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-chi_sim_vert | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-chi_tra   | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-chi_tra_vert | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-deu       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-ell       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-eng       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-fra       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-ita       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-jpn       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-jpn_vert  | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-nld       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-pol       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-por       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-rus       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-spa       | 0:4.1.0-13.fc45 | noarch
tesseract-langpack-tur       | 0:4.1.0-13.fc45 | noarch
tesseract-libs               | 0:5.5.5-1.fc45 | x86_64
tesseract-tessdata-doc       | 0:4.1.0-13.fc45 | noarch
thermald                     | 0:2.5.13-3.fc45 | x86_64
time                         | 0:1.9-29.fc45 | x86_64
tiptop                       | 0:2.3.2-8.fc45 | x86_64
tiwilink-firmware            | 0:20261124-1.fc45 | noarch
tk                           | 1:9.0.4-1.fc45 | x86_64
tmux                         | 0:3.8-2.fc45 | x86_64
toolbox                      | 0:0.4-1.fc45 | x86_64
tpm2-tools                   | 0:5.8-1.fc45 | x86_64
tpm2-tss                     | 0:4.2.3-1.fc45 | x86_64
tpm2-tss-fapi                | 0:4.2.3-1.fc45 | x86_64
traceroute                   | 3:2.1.6-5.fc45 | x86_64
tree                         | 0:2.3.1-2.fc45 | x86_64
tslib                        | 0:1.24-3.fc45 | x86_64
tuned                        | 0:2.29.0-1.fc45 | noarch
tuned-ppd                    | 0:2.29.0-1.fc45 | noarch
turbojpeg                    | 0:3.1.4.1-2.fc45 | x86_64
twitter-twemoji-fonts        | 0:14.0.2-11.fc45 | noarch
twolame-libs                 | 0:0.4.0-10.fc45 | i686
twolame-libs                 | 0:0.4.0-10.fc45 | x86_64
tzdata                       | 0:2026f-1.fc45 | noarch
udev-hid-bpf                 | 0:2.2.0.20251121-5.fc45 | x86_64
udev-hid-bpf-stable          | 0:2.2.0.20251121-5.fc45 | x86_64
udftools                     | 0:2.3-14.fc45 | x86_64
udica                        | 0:0.2.8-14.fc45 | noarch
udisks2                      | 0:2.12.0-1.fc45 | x86_64
unar                         | 0:1.10.8-17.fc45 | x86_64
unbound-anchor               | 0:1.26.3-1.fc45 | x86_64
unbound-libs                 | 0:1.26.3-1.fc45 | x86_64
unicode-ucd                  | 0:18.0.0-2.fc45 | noarch
unity-gtk-module-common      | 0:0.0.0+17.04.20170403-25.fc45 | noarch
unity-gtk3-module            | 0:0.0.0+17.04.20170403-25.fc45 | x86_64
unzip                        | 0:6.0-71.fc45 | x86_64
upower                       | 0:1.91.6-1.fc45 | x86_64
upower-libs                  | 0:1.91.6-1.fc45 | x86_64
uresourced                   | 0:0.5.6-1.fc45 | x86_64
uriparser                    | 0:1.0.3-1.fc45 | x86_64
urw-base35-bookman-fonts     | 0:20200910-29.fc45 | noarch
urw-base35-c059-fonts        | 0:20200910-29.fc45 | noarch
urw-base35-d050000l-fonts    | 0:20200910-29.fc45 | noarch
urw-base35-fonts             | 0:20200910-29.fc45 | noarch
urw-base35-fonts-common      | 0:20200910-29.fc45 | noarch
urw-base35-gothic-fonts      | 0:20200910-29.fc45 | noarch
urw-base35-nimbus-mono-ps-fonts | 0:20200910-29.fc45 | noarch
urw-base35-nimbus-roman-fonts | 0:20200910-29.fc45 | noarch
urw-base35-nimbus-sans-fonts | 0:20200910-29.fc45 | noarch
urw-base35-p052-fonts        | 0:20200910-29.fc45 | noarch
urw-base35-standard-symbols-ps-fonts | 0:20200910-29.fc45 | noarch
urw-base35-z003-fonts        | 0:20200910-29.fc45 | noarch
usb_modeswitch               | 0:2.6.2-6.fc45 | x86_64
usb_modeswitch-data          | 0:20191128-16.fc45 | noarch
usbip                        | 0:5.7.9-15.fc45 | x86_64
usbmuxd                      | 0:1.1.1^20251205git3ded00c-2.fc45 | x86_64
usbredir                     | 0:0.15.0-4.fc45 | x86_64
usbutils                     | 0:019-3.fc45 | x86_64
userspace-rcu                | 0:0.15.6-2.fc45 | x86_64
util-linux                   | 0:2.42.4-1.fc45 | x86_64
util-linux-core              | 0:2.42.4-1.fc45 | x86_64
v4l-utils                    | 0:1.32.0-4.fc45 | x86_64
vazirmatn-vf-fonts           | 0:33.003-17.fc45 | noarch
vid.stab                     | 0:1.1.1-9.fc45 | x86_64
vim-common                   | 2:9.2.1514-1.fc45 | noarch
vim-data                     | 2:9.2.1514-1.fc45 | noarch
vim-enhanced                 | 2:9.2.1514-1.fc45 | x86_64
vim-filesystem               | 2:9.2.1514-1.fc45 | noarch
vim-minimal                  | 2:9.2.1514-1.fc45 | x86_64
virglrenderer                | 0:1.3.0-2.fc45 | x86_64
virt-manager                 | 0:5.1.0-5.fc45 | noarch
virt-manager-common          | 0:5.1.0-5.fc45 | noarch
virt-what                    | 0:1.27-6.fc45 | x86_64
virtiofsd                    | 0:1.15.0-1.fc45 | x86_64
virtualbox-guest-additions   | 0:7.2.22-1.fc45 | x86_64
vkBasalt                     | 0:0.3.2.10-9.fc45 | i686
vkBasalt                     | 0:0.3.2.10-9.fc45 | x86_64
vlc-libs                     | 1:3.0.24-3.fc45 | x86_64
vlc-plugin-ffmpeg            | 1:3.0.24-3.fc45 | x86_64
vlc-plugin-gstreamer         | 1:3.0.24-3.fc45 | x86_64
vlc-plugin-pipewire          | 0:4-1.fc45 | x86_64
vlc-plugin-pulseaudio        | 1:3.0.24-3.fc45 | x86_64
vlc-plugins-base             | 1:3.0.24-3.fc45 | x86_64
vlc-plugins-video-out        | 1:3.0.24-3.fc45 | x86_64
vo-amrwbenc                  | 0:0.1.3-25.fc45 | i686
vo-amrwbenc                  | 0:0.1.3-25.fc45 | x86_64
volume_key-libs              | 0:0.3.12-33.fc45 | x86_64
vpnc-script                  | 0:20230907-8.git5b9e7e4c.fc45 | noarch
vte-profile                  | 0:0.84.3-1.fc45 | x86_64
vte291                       | 0:0.84.3-1.fc45 | x86_64
vulkan-loader                | 0:1.4.363.0-1.fc45 | i686
vulkan-loader                | 0:1.4.363.0-1.fc45 | x86_64
vulkan-tools                 | 0:1.4.363.0-1.fc45 | x86_64
wavpack                      | 0:5.9.0-3.fc45 | x86_64
waydroid                     | 0:1.6.3-2.fc45 | noarch
waydroid-selinux             | 0:1.6.3-2.fc45 | noarch
wayland-utils                | 0:1.3.0-4.fc45 | x86_64
waypipe                      | 0:0.11.2-2.fc45 | x86_64
webkit2gtk4.1                | 0:2.54.5-1.fc45 | x86_64
webkitgtk6.0                 | 0:2.54.5-1.fc45 | x86_64
webrtc-audio-processing      | 0:2.1-11.fc45 | i686
webrtc-audio-processing      | 0:2.1-11.fc45 | x86_64
wget2                        | 0:2.3.0-3.fc45 | x86_64
wget2-libs                   | 0:2.3.0-3.fc45 | x86_64
wget2-wget                   | 0:2.3.0-3.fc45 | x86_64
which                        | 0:2.26-1.fc45 | x86_64
whois                        | 0:5.6.6-2.fc45 | x86_64
whois-nls                    | 0:5.6.6-2.fc45 | noarch
wireguard-tools              | 0:1.0.20260223-2.fc45 | x86_64
wireless-regdb               | 0:2026.09.03-1.fc45 | noarch
wl-clipboard                 | 0:2.3.0-2.fc45 | x86_64
wlr-randr                    | 0:0.5.0-4.fc45 | x86_64
wlroots                      | 0:0.20.2-2.fc45 | x86_64
wmctrl                       | 0:1.07-42.fc45 | x86_64
words                        | 0:3.0-64.fc45 | noarch
wpa_supplicant               | 1:2.12.1-1.fc45 | x86_64
wsdd                         | 0:0.8-7.fc45 | noarch
wslay                        | 0:1.1.1-9.fc45 | x86_64
xapian-core-libs             | 0:1.4.31-2.fc45 | x86_64
xapp-symbolic-icons          | 0:1.1.2-1.fc45 | noarch
xapps                        | 0:3.4.5-1.fc45 | x86_64
xcb-util                     | 0:0.4.1-10.fc45 | x86_64
xcb-util-cursor              | 0:0.1.6-3.fc45 | x86_64
xcb-util-errors              | 0:1.0.1-8.fc45 | x86_64
xcb-util-image               | 0:0.4.1-10.fc45 | x86_64
xcb-util-keysyms             | 0:0.4.1-10.fc45 | x86_64
xcb-util-renderutil          | 0:0.3.10-10.fc45 | x86_64
xcb-util-wm                  | 0:0.4.2-10.fc45 | x86_64
xdg-dbus-proxy               | 0:0.1.9-1.fc45 | x86_64
xdg-desktop-portal           | 0:1.22.2-1.fc45 | x86_64
xdg-desktop-portal-gtk       | 0:1.15.3-6.fc45 | x86_64
xdg-desktop-portal-kde       | 0:6.8.4-2.fc45 | x86_64
xdg-native-messaging-proxy   | 0:0.1.0-4.fc45 | x86_64
xdg-terminal-exec            | 0:0.14.4-1.fc45 | noarch
xdg-user-dirs                | 0:0.20-2.fc45 | x86_64
xdg-utils                    | 0:1.2.1-6.fc45 | noarch
xdotool                      | 1:4.20260303.1-1.fc45 | x86_64
xdpyinfo                     | 0:1.4.0-2.fc45 | x86_64
xdriinfo                     | 0:1.0.8-1.fc45 | x86_64
xen-libs                     | 0:4.21.3-2.fc45 | x86_64
xen-licenses                 | 0:4.21.3-2.fc45 | x86_64
xfsprogs                     | 0:7.1.1-1.fc45.1 | x86_64
xhost                        | 0:1.0.10-3.fc45 | x86_64
xkbcomp                      | 0:1.5.0-3.fc45 | x86_64
xkeyboard-config             | 0:2.48-4.fc45 | noarch
xmessage                     | 0:1.0.7-10.fc45 | x86_64
xml-common                   | 0:0.6.3-70.fc45 | noarch
xmlsec1                      | 1:1.3.11-7.fc45 | x86_64
xmlsec1-openssl              | 1:1.3.11-7.fc45 | x86_64
xmodmap                      | 0:1.0.12-4.fc45 | x86_64
xorg-x11-server-common       | 0:21.1.26-1.fc45 | x86_64
xorg-x11-server-Xvfb         | 0:21.1.26-1.fc45 | x86_64
xorg-x11-xauth               | 1:1.1.5-6.fc45 | x86_64
xorg-x11-xinit               | 0:1.4.3-6.fc45 | x86_64
xorriso                      | 0:1.5.8-3.fc45 | x86_64
xprop                        | 0:1.2.8-6.fc45 | x86_64
xrandr                       | 0:1.5.4-3.fc45 | x86_64
xrdb                         | 0:1.2.3-3.fc45 | x86_64
xsettingsd                   | 0:1.0.4-1.fc45 | x86_64
xvidcore                     | 0:1.3.7-20.fc45 | i686
xvidcore                     | 0:1.3.7-20.fc45 | x86_64
xwininfo                     | 0:1.1.7-2.fc45 | x86_64
xxd                          | 2:9.2.1514-1.fc45 | x86_64
xxhash-libs                  | 0:0.8.4-2.fc45 | x86_64
xz                           | 1:5.8.3-2.fc45 | x86_64
xz-devel                     | 1:5.8.3-2.fc45 | x86_64
xz-libs                      | 1:5.8.3-2.fc45 | i686
xz-libs                      | 1:5.8.3-2.fc45 | x86_64
yad                          | 0:9.3-15.fc45 | x86_64
yama-ptrace-enable           | 0:0.197-1.fc45 | noarch
yaml-cpp                     | 0:0.8.0-6.fc45 | x86_64
ydotool                      | 0:1.0.4-8.fc44 | x86_64
ykclient                     | 0:2.15-24.fc45 | x86_64
ykpers                       | 0:1.20.0-19.fc45 | x86_64
yubikey-manager              | 0:5.9.2-2.20260630git60ab055.fc45 | noarch
yyjson                       | 0:0.12.0-3.fc45 | x86_64
zchunk-libs                  | 0:1.5.5-1.fc45 | x86_64
zenity                       | 0:4.2.2-5.fc45 | x86_64
zerofree                     | 0:1.1.1-18.fc45 | x86_64
zeromq                       | 0:4.3.5-24.fc45 | x86_64
zimg                         | 0:3.0.6-3.fc44 | x86_64
zip                          | 0:3.0-46.fc45 | x86_64
zix                          | 0:0.8.0-3.fc45 | x86_64
zlib-ng-compat               | 0:2.3.3-6.fc45 | i686
zlib-ng-compat               | 0:2.3.3-6.fc45 | x86_64
zlib-ng-compat-devel         | 0:2.3.3-6.fc45 | x86_64
zram-generator               | 0:1.2.1-6.fc45 | x86_64
zram-generator-defaults      | 0:1.2.1-6.fc45 | noarch
zsh                          | 0:5.9.2-3.fc45 | x86_64
zstd                         | 0:1.6.0-1.fc45 | x86_64
zvbi                         | 0:0.2.46-1.fc45 | i686
zvbi                         | 0:0.2.46-1.fc45 | x86_64
zxing-cpp                    | 0:2.2.1-9.fc45 | x86_64
```

</details>

<details>
<summary>Audinux (2)</summary>

```text
ladspa-noise-suppression-for-voice | 0:1.22-4.fc45 | x86_64
license-noise-suppression-for-voice | 0:1.22-4.fc45 | x86_64
```

</details>

<details>
<summary>Docker (4)</summary>

```text
docker-buildx-plugin         | 0:0.39.1-1.fc45 | x86_64
docker-ce                    | 3:29.10.2-1.fc45 | x86_64
docker-ce-cli                | 1:29.10.2-1.fc45 | x86_64
docker-compose-plugin        | 0:5.8.1-1.fc45 | x86_64
```

</details>

<details>
<summary>Fedora Copr projects (25)</summary>

```text
bazaar                       | 0:0.10.0-6.fc45 | x86_64
bees                         | 0:0.11-1.fc45 | x86_64
ds-inhibit                   | 0:0.0.git.7588.352f6387.dirty.3od9c2-2.fc45 | noarch
fw-ectool                    | 0:v0.3.3-3.20221204.git54c1403.fc44 | x86_64
fw-fanctrl                   | 0:1.1.0-1.fc45 | x86_64
galileo-mura                 | 0:0.0.git.7704.d9e4df6d-1.fc45 | x86_64
gcadapter_oc                 | 0:0.0.git.30.1fac57e3-1.fc45 | x86_64
inputattach-cec-units        | 0:2-1.fc45 | noarch
jupiter-fan-control          | 0:0.0.git.8016.df4851bf.dirty.3tc7zv-1.fc45 | noarch
jupiter-hw-support-btrfs     | 0:0.0.git.9079.7135f70a-4.fc45 | x86_64
krunner-bazaar               | 0:1.4.0-1.fc45 | x86_64
krunner-yafti                | 0:1.0.3-1.fc45 | x86_64
kvmfr                        | 0:0.0.git.33.42ead69f-1.fc45 | x86_64
linux-cec                    | 0:0.2.1-1.20260807git2b7a801.fc46 | x86_64
nerd-fonts                   | 0:3.5.1-0.1.fc45 | noarch
oversteer-udev               | 0:0.0.git.415.7f6b3ad8-1.fc45 | noarch
ryzenadj                     | 0:0.0.git.291.b67cd776-1.fc45 | x86_64
sdgyrodsu                    | 0:0.0.git.256.243c44a1-1.fc45 | x86_64
steamdeck-dsp                | 0:0.69-1.fc45 | x86_64
steamdeck-kde-presets        | 0:0.0.git.9106.504b9fe9-1.fc45 | noarch
system76-driver              | 0:0.0.git.3.ad4a416f-1.fc45 | x86_64
system76-io                  | 0:0.0.git.3.0ab6b273-1.fc45 | x86_64
ublue-setup-services         | 0:0.1.8-1.fc43 | noarch
vhba                         | 0:20260313-1.fc45 | x86_64
xone-kmod-common             | 0:1000.0.0.git.1442.85e53359-2.fc45 | noarch
```

</details>

<details>
<summary>Linux Community and OGC maintainers (5)</summary>

```text
kernel                       | 0:7.3.9-ogc1.1.fc45 | x86_64
kernel-core                  | 0:7.3.9-ogc1.1.fc45 | x86_64
kernel-devel                 | 0:7.3.9-ogc1.1.fc45 | x86_64
kernel-devel-matched         | 0:7.3.9-ogc1.1.fc45 | x86_64
kernel-modules               | 0:7.3.9-ogc1.1.fc45 | x86_64
```

</details>

<details>
<summary>Microsoft Corporation (1)</summary>

```text
code                         | 0:1.151.1-1797643298.el8 | x86_64
```

</details>

<details>
<summary>negativo17.org (62)</summary>

```text
davs2-libs                   | 0:1.7^20220903gitb41cf11-7.fc45 | i686
davs2-libs                   | 0:1.7^20220903gitb41cf11-7.fc45 | x86_64
ffmpeg                       | 1:9.0.3-1.fc45 | x86_64
ffmpeg-libs                  | 1:9.0.3-1.fc45 | x86_64
intel-gmmlib                 | 1:22.10.2-1.fc45 | x86_64
intel-mediasdk               | 1:23.2.2-2.fc45 | x86_64
intel-vaapi-driver           | 1:2.4.5-2.fc45 | x86_64
kvazaar-libs                 | 0:2.3.2-1.fc45 | i686
kvazaar-libs                 | 0:2.3.2-1.fc45 | x86_64
LCEVCdec                     | 0:4.3.2-1.fc45 | i686
LCEVCdec                     | 0:4.3.2-1.fc45 | x86_64
libavcodec                   | 1:9.0.3-1.fc45 | i686
libavcodec                   | 1:9.0.3-1.fc45 | x86_64
libavdevice                  | 1:9.0.3-1.fc45 | x86_64
libavfilter                  | 1:9.0.3-1.fc45 | x86_64
libavformat                  | 1:9.0.3-1.fc45 | x86_64
libavutil                    | 1:9.0.3-1.fc45 | i686
libavutil                    | 1:9.0.3-1.fc45 | x86_64
libde265                     | 0:1.1.3-1.fc45 | i686
libde265                     | 0:1.1.3-1.fc45 | x86_64
libevdi                      | 0:1.15.1-3.fc45 | x86_64
libfdk-aac                   | 1:3.0.0-1.fc45 | i686
libfdk-aac                   | 1:3.0.0-1.fc45 | x86_64
libfreeaptx                  | 0:0.2.2-2.fc45 | x86_64
libheif                      | 1:1.23.7-1.fc45 | i686
libheif                      | 1:1.23.7-1.fc45 | x86_64
liblc3plus                   | 0:1.6.1-1.fc45 | x86_64
libquirc                     | 0:1.2^20250520git927d680-1.fc45 | x86_64
libswresample                | 1:9.0.3-1.fc45 | i686
libswresample                | 1:9.0.3-1.fc45 | x86_64
libswscale                   | 1:9.0.3-1.fc45 | x86_64
libva                        | 1:2.24.1-1.fc45 | i686
libva                        | 1:2.24.1-1.fc45 | x86_64
libva-intel-media-driver     | 1:26.4.0-1.fc45 | x86_64
libxavs                      | 0:0.1.55~20110821svnr55-3.fc45 | i686
libxavs                      | 0:0.1.55~20110821svnr55-3.fc45 | x86_64
mpeghdec                     | 0:4.0.1-2.fc45 | i686
mpeghdec                     | 0:4.0.1-2.fc45 | x86_64
openh264                     | 1:2.6.0-1.fc45 | i686
openh264                     | 1:2.6.0-1.fc45 | x86_64
pipewire-libs-extra          | 0:1.6.11-2.fc45 | x86_64
rar                          | 1:7.30-1.fc45 | x86_64
svt-jpeg-xs                  | 0:0.10.0~20260918git9aa0285-1.fc45 | x86_64
uavs3d-libs                  | 0:1.2.0~20251213git0e20d2c-8.fc45 | i686
uavs3d-libs                  | 0:1.2.0~20251213git0e20d2c-8.fc45 | x86_64
uld                          | 0:1.00.39.12-3.fc45 | x86_64
uvg266-libs                  | 0:0.8.1-1.fc45 | i686
uvg266-libs                  | 0:0.8.1-1.fc45 | x86_64
vvdec-libs                   | 0:3.3.0-1.fc45 | i686
vvdec-libs                   | 0:3.3.0-1.fc45 | x86_64
vvenc-libs                   | 0:1.14.0-1.fc45 | i686
vvenc-libs                   | 0:1.14.0-1.fc45 | x86_64
x264-libs                    | 1:0.165-39.20250910git0480cb0.fc45 | i686
x264-libs                    | 1:0.165-39.20250910git0480cb0.fc45 | x86_64
x265-libs                    | 1:4.3-1.fc45 | i686
x265-libs                    | 1:4.3-1.fc45 | x86_64
xavs2-libs                   | 0:1.4-2.fc45 | i686
xavs2-libs                   | 0:1.4-2.fc45 | x86_64
xevd-libs                    | 1:0.8.0-1.fc45 | i686
xevd-libs                    | 1:0.8.0-1.fc45 | x86_64
xeve-libs                    | 1:0.7.1-1.fc45 | i686
xeve-libs                    | 1:0.7.1-1.fc45 | x86_64
```

</details>

<details>
<summary>RPM Fusion (2)</summary>

```text
broadcom-wl                  | 0:6.30.223.271-29.fc45 | noarch
v4l2loopback                 | 0:0.15.4-2.fc45 | x86_64
```

</details>

<details>
<summary>Sigstore (1)</summary>

```text
cosign                       | 0:3.1.7-1 | x86_64
```

</details>

<details>
<summary>Terra (85)</summary>

```text
ayaneo-platform              | 0:0.3.5-1.fc45 | noarch
bazzite-portal               | 0:0.2.6-1.fc45 | noarch
bazzite-updater              | 0:1.5.1-1.fc45 | x86_64
bpfrag                       | 0:0.19.1-1.fc45 | x86_64
bpftune                      | 0:0.4~2-1.fc45 | x86_64
cardwire                     | 0:0.12.4-1.fc45 | x86_64
cardwire-gui                 | 0:0.12.4-1.fc45 | x86_64
cicpoffs                     | 0:1.0.0-1.fc45 | x86_64
dmemcg-booster               | 0:0.1.3-1.fc45 | x86_64
framework-system             | 0:0.6.7-1.fc45 | x86_64
game-devices-udev            | 0:1.1-1.fc45 | noarch
gamemode-news-hook           | 0:1.4.0-1.fc45 | noarch
gamescope-session            | 0:0~20261211git.c285a78-1.fc45 | noarch
gamescope-session-ogui-steam | 0:0~20260325git.fbdc768-2.fc45 | noarch
gamescope-session-steam      | 0:0~20260919git.82c45fc-1.fc45 | noarch
hid-hori                     | 0:1.1.3-1.fc45 | noarch
hid-hori-akmod-modules       | 0:1.1.3-1.fc45 | noarch
hid-tmff2                    | 0:0.83^20261128git.de19c2c-1.fc45 | noarch
hid-tmff2-akmod-modules      | 0:0.83^20261128git.de19c2c-1.fc45 | noarch
inputplumber                 | 0:0.86.1-1.fc45 | x86_64
kcgroups-dmemcg              | 0:0.2-1.fc45 | x86_64
logitech-trueforce           | 0:0.43.6-2.fc45 | noarch
ls-iommu                     | 0:2.3.0-1.fc45 | x86_64
mesa-dri-drivers             | 1:26.3.2-1.fc45 | i686
mesa-dri-drivers             | 1:26.3.2-1.fc45 | x86_64
mesa-filesystem              | 1:26.3.2-1.fc45 | i686
mesa-filesystem              | 1:26.3.2-1.fc45 | x86_64
mesa-libEGL                  | 1:26.3.2-1.fc45 | i686
mesa-libEGL                  | 1:26.3.2-1.fc45 | x86_64
mesa-libgbm                  | 1:26.3.2-1.fc45 | i686
mesa-libgbm                  | 1:26.3.2-1.fc45 | x86_64
mesa-libGL                   | 1:26.3.2-1.fc45 | i686
mesa-libGL                   | 1:26.3.2-1.fc45 | x86_64
mesa-vulkan-drivers          | 1:26.3.2-1.fc45 | i686
mesa-vulkan-drivers          | 1:26.3.2-1.fc45 | x86_64
nct6687d                     | 0:1.0^20261211git.834ff3a-2.fc45 | noarch
new-lg4ff                    | 0:0.5.0^20250528git.2092db1-4.fc45 | noarch
new-lg4ff-akmod-modules      | 0:0.5.0^20250528git.2092db1-4.fc45 | noarch
opengamepadui                | 0:0.46.1-8.fc45 | x86_64
openrazer                    | 0:3.12.5-2.fc45 | noarch
plasma-foreground-booster-dmemcg | 0:0.2-1.fc45 | x86_64
powerbuttond                 | 0:4.2-2.fc45 | x86_64
powerstation                 | 0:0.10.2-1.fc45 | x86_64
python3-protobuf             | 0:7.37.1-1.fc45 | x86_64
qt6-controllable             | 0:0.4.0-2.fc45 | x86_64
rom-properties               | 0:2.9-1.fc45 | x86_64
rom-properties-common        | 0:2.9-1.fc45 | noarch
rom-properties-kf6           | 0:2.9-1.fc45 | x86_64
rom-properties-utils         | 0:2.9-1.fc45 | x86_64
ryzen_smu                    | 0:0.1.7^20260815git.d298366-2.fc45 | noarch
ryzen_smu-akmod-modules      | 0:0.1.7^20260815git.d298366-2.fc45 | noarch
sc0710                       | 0:0^20261208git.73fbf2e-1.fc45 | noarch
ScopeBuddy                   | 0:1.5.1-2.fc45 | noarch
scx-scheds                   | 0:1.1.5-1.fc45 | x86_64
scx-tools                    | 0:1.2.0-1.fc45 | x86_64
steam                        | 0:1.0.0.87-5.fc45 | x86_64
steam-notif-daemon           | 0:1.0.1-1.fc45 | x86_64
t150-driver                  | 0:1.0^20250225git.f7ecb30-4.fc45 | noarch
terra-bluez                  | 0:5.87+1.git8750129efca8-2.fc45 | x86_64
terra-bluez-cups             | 0:5.87+1.git8750129efca8-2.fc45 | x86_64
terra-bluez-libs             | 0:5.87+1.git8750129efca8-2.fc45 | i686
terra-bluez-libs             | 0:5.87+1.git8750129efca8-2.fc45 | x86_64
terra-bluez-obexd            | 0:5.87+1.git8750129efca8-2.fc45 | x86_64
terra-gamescope              | 1:3.17.2^1-1.fc45 | x86_64
terra-gamescope-libs         | 1:3.17.2^1-1.fc45 | i686
terra-gamescope-libs         | 1:3.17.2^1-1.fc45 | x86_64
terra-gpg-keys               | 0:45-3 | noarch
terra-mangohud               | 0:0.8.4-2.fc45 | i686
terra-mangohud               | 0:0.8.4-2.fc45 | x86_64
terra-release                | 0:45-6 | noarch
terra-release-extras         | 0:45-6 | noarch
terra-release-mesa           | 0:45-6 | noarch
terra-wireplumber            | 0:0.5.18-2.fc45 | x86_64
terra-wireplumber-libs       | 0:0.5.18-2.fc45 | x86_64
terra-xorg-x11-server-Xwayland | 0:26.0.99.903-1.fc45 | x86_64
udev-joystick-blacklist-rm   | 0:0^20260415git1c5c9cc-2.fc45 | noarch
umu-launcher                 | 0:1.4.4-2.fc45 | x86_64
umu-wrapper                  | 0:0.2.0-1.fc45 | x86_64
uupd                         | 0:1.5.10-1.fc45 | x86_64
vpower                       | 0:1.6.5-1.fc45 | x86_64
vulkan-low-latency-layer     | 0:0.2.0-1.fc45 | x86_64
webapp-manager               | 0:master.mint22-3.fc45 | noarch
xwiimote-ng                  | 0:3.0.1-1.fc45 | x86_64
zenergy                      | 0:1.0^20261116git.2a40d24-2.fc45 | noarch
zenergy-akmod-modules        | 0:1.0^20261116git.2a40d24-2.fc45 | noarch
```

</details>

<details>
<summary>ublue-os (5)</summary>

```text
ublue-os-just                | 0:0.57-3.fc45 | noarch
ublue-os-luks                | 0:0.3-1.fc44 | noarch
ublue-os-media-automount-udev | 0:0.21-1.fc45 | noarch
ublue-os-selinux-workarounds | 0:0.1-1.fc45 | noarch
ublue-os-signing             | 0:0.5-1.fc45 | noarch
```

</details>

<details>
<summary>Vendor unspecified (23)</summary>

```text
containerd.io                | 0:2.4.3-1.fc45 | x86_64
kmod-ayaneo-platform         | 0:0.3.5-1.fc45 | x86_64
kmod-evdi                    | 0:1.15.1-1.fc45 | x86_64
kmod-gcadapter_oc            | 0:0.0.git.30.1fac57e3-1.fc45 | x86_64
kmod-hid-hori                | 0:1.1.3-1.fc45 | x86_64
kmod-hid-tmff2               | 0:0.83^20261128git.de19c2c-1.fc45 | x86_64
kmod-kvmfr                   | 0:0.0.git.33.42ead69f-1.fc45 | x86_64
kmod-logitech-trueforce      | 0:0.43.6-2.fc45 | x86_64
kmod-nct6687d                | 0:1.0^20261211git.834ff3a-2.fc45 | x86_64
kmod-new-lg4ff               | 0:0.5.0^20250528git.2092db1-4.fc45 | x86_64
kmod-openrazer               | 0:3.12.5-1.fc45 | x86_64
kmod-ryzen_smu               | 0:0.1.7^20260815git.d298366-2.fc45 | x86_64
kmod-sc0710                  | 0:0^20261208git.73fbf2e-1.fc45 | x86_64
kmod-system76-driver         | 0:0.0.git.3.ad4a416f-1.fc45 | x86_64
kmod-system76-io             | 0:0.0.git.3.0ab6b273-1.fc45 | x86_64
kmod-t150-driver             | 0:1.0^20250225git.f7ecb30-4.fc45 | x86_64
kmod-v4l2loopback            | 0:0.15.4-2.fc45 | x86_64
kmod-vhba                    | 0:20260313-1.fc45 | x86_64
kmod-wl                      | 0:6.30.223.271-64.fc45 | x86_64
kmod-xone                    | 0:1000.0.0.git.1442.85e53359-2.fc45 | x86_64
kmod-zenergy                 | 0:1.0^20261116git.2a40d24-2.fc45 | x86_64
tailscale                    | 0:1.106.6-1 | x86_64
ublue-os-akmods-addons       | 0:0.8-1.fc45 | noarch
```

</details>

[Back to the package inventory](#package-inventory)

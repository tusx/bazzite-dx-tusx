# Security updates for Bazzite DX TUSX

**The package bot can change the next recipe. Only an authorized release changes what users can download.** A device must follow the intended signed channel and boot the corrected deployment to pick up a fix.

## Where the changes come from

| Source | What is automated | What needs review |
| --- | --- | --- |
| [Bazzite DX](https://github.com/ublue-os/bazzite) | Maintenance tracks compatible signed DX stable digests by default. Set `FOLLOW_DX=disabled` to freeze the base. See [DX rollback and resume](README.md#roll-back-a-dx-update). | Upstream supplies the kernel and most of the OS. A Fedora major change or unexpected package set needs review. A fixed base must come from a trusted upstream release. |
| Fedora | Daily maintenance resolves the requested Node.js family including npm, and Syncthing. It verifies the Fedora RPM signatures and records exact versions and SHA-256 hashes. | New package names, changed dependencies and architecture changes require reviewed code. |
| mergerfs | Builds verify the archive and license hashes pinned in main. | This standalone binary is outside Fedora advisory coverage. Review each release and both hashes on main. Remove it if its safety is in doubt. |

The bot integrates accepted changes directly into the public `packages` branch. That branch holds a single JSON file. The workflow and allowed package set come from protected `main`. There is no upstream Git merge and no need to clone Bazzite on a user's device.

## Keep builds manual

1. In **Settings → Secrets and variables → Actions → Variables**, leave `AUTO_FOLLOW` and `AUTO_MERGE_LOCKS` unset. Keep the reviewed CI and billing prerequisites in the [release controls](README.md#release-controls).
2. Start **Actions → Maintain package snapshots → Run workflow → main** with the inputs empty, or wait for the scheduled run. The first successful run creates the package history. Inspect the diff and copy the full package commit SHA from the run summary or branch.
3. Open **Actions → Build and verify Bazzite DX TUSX → Run workflow → main**. Uncheck **Capacity check only**, leave **bootstrap** off and paste that SHA in `package_snapshot`. A blank input uses the main lock, which can be older and may include packages you removed on the package branch. `latest` follows the current package branch for this run and rejects a moving head during validation.
4. To test a candidate, leave publication off. Test images are public and signed with the test key. To release, enable publication for the intended channel in a fresh run with the selected SHA. Look for the VM and promotion results. An unchanged release can skip rebuilding.

Only enable `AUTO_FOLLOW=enabled` if automatic **stable** builds are wanted. Also set `FOLLOW_PACKAGES=enabled` for those builds to use the latest package branch. Without that second switch automatic builds use main's lock. Device updates and the security channel are independent of these build controls.

## What happens on a report

The read-only check obtains Fedora's current HTTPS metalink for the selected release. It follows the SHA-256 chain from the repository index to compressed and unpacked updateinfo. Missing, stale or unverifiable metadata blocks the check. Stable Fedora security updates and entries with CVE references set a minimum [RPM epoch, version and release](https://rpm.org/docs/latest/man/rpm-version.7) for each matching package and architecture. The check runs during maintenance, before building and after VM testing.

* Prefer a signed fix when it clears the checks. Reject automatic repacks or regressions. Retain an unaffected prior group if a newly resolved update fails policy.
* If an affected version already entered the branch, fall back to an allowed group from the main lock on the same base when possible. If neither clears the checks, omit the entire affected group and mark it in `quarantine`. A later acceptable resolution can reinstate it. If a held group becomes unsafe, it stays omitted until an owner intervenes.
* To block a confirmed compromise independently of Fedora, submit an owner-reviewed change to [blocked.json](build_files/blocked.json). Use a JSON array of exact RPM keys from the lock or lowercase 64-character SHA-256 values for RPM files, the mergerfs archive or the DX manifest. Strip the `sha256:` prefix. A blocked base stops the build. Resolve it with an approved replacement base.
* A release signature verifies origin. It cannot establish that code is safe. Fedora updateinfo is not a complete vulnerability database, particularly for newly reported flaws without an advisory, bundles, the DX base, Flatpaks or third-party archives. Monitor those separately. A failed maintenance job is a reason to investigate. It does not patch an installed device.

## Respond to a suspect package

1. Set `PROMOTE_STABLE=paused` and disable Auto Follow. Inspect any queued or running jobs and hold updates on affected devices separately. Keep a potentially compromised machine isolated. If CI, a key or a device may have been compromised, recover from trusted media and rotate affected credentials from a clean system.
2. Compare the actual published source, lock, base, RPM versions and affected range. Choose a verified unaffected version. If no safe version is available, remove the group. For an immediate whole-image fallback use the [stable rollback procedure](README.md#emergency-security-rollback) with two verified image digests and a dry run first. Moving a tag cannot undo an installed or staged update.
3. For a targeted change, run **Maintain package snapshots** from main. Pick one row. Leave the other fields blank and switches off.

| Goal | Input | Result |
| --- | --- | --- |
| Remove Node.js and npm | `remove_packages=nodejs` | Omits the entire Node.js group until an explicit restore. |
| Remove multiple groups | `remove_packages=syncthing,mergerfs` | Omits both. Check mount and service requirements first. |
| Restore or downgrade Syncthing | `restore_packages=syncthing` and `restore_snapshot` set to a full package SHA or `main` | Only the selected group changes. The version is held, subject to the current security checks. |
| Resume normal resolution | `restore_packages=syncthing` and `restore_snapshot=latest` | Resolves fresh inputs and clears the manual hold for that group. |

Select an exact snapshot after the edit. Historical RPMs may no longer be on mirrors. Missing bytes, changed checksums or unexpected dependency changes stop the build. Never bypass these checks. Historical mergerfs changes require a reviewed main pin. If removing a group still leaves its executables in the base, correct the base before releasing.

## Publish a security release

1. Set `SECURITY_CHANNEL=enabled`. Use **Build and verify Bazzite DX TUSX** with `release_channel=security`, the exact corrected package SHA and publication off. You can do this during the hold. Review every difference from the last security release, including the upstream base. This is a full image.
2. Once the incident is contained, restore `PROMOTE_STABLE=enabled` with Auto Follow still off. Run the verified selection again with publication on. Confirm the digest, production signature, channel claim and provenance using [signed deployment](README.md#signed-deployment-and-rollback).
3. This updates only `ghcr.io/tusx/bazzite-dx-tusx:security`. To repair `:stable` as well, publish an approved correction there separately. If a security image is affected, pin a known-good signed digest on clients and publish a corrected security image. The emergency tag rollback workflow operates on stable only.

## Opt a device in

Wait for the first signed security release. Use a compatible, backed-up atomic installation with the verified repository policy and a known-good fallback. Do not run this on Debian. Review the exact signed channel claims and digest before switching. The shared repository key alone does not enforce channel identity or freshness.

```bash
bootc status --json
sudo bootc switch --retain --enforce-container-sigpolicy ghcr.io/tusx/bazzite-dx-tusx:security
bootc status --json
```

Verify the staged digest and `containerPolicy` before a planned reboot. Afterwards check the booted digest, rollback deployment and `systemctl status uupd.timer`. A device follows one origin at a time. A security subscriber receives the owner's security releases and may miss stable-only changes. Switch back with the same verified [bootc switch](https://github.com/bootc-dev/bootc/blob/main/docs/src/man/bootc-switch.8.md) procedure using `:stable`. Keep verified backups. OS rollback cannot undo changes to user data or persistent services.

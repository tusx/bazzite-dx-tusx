# Bazzite DX TUSX

A single x86-64 KDE bootable OCI derivative of [Bazzite DX](https://github.com/ublue-os/bazzite).
**Experimental. No boot-tested release is claimed by this source tree.**
Use only a promoted digest with verifiable release evidence.

The signed DX base supplies the kernel, AMD firmware and Mesa, Plasma,
KDE Connect, NFS utilities, Waydroid, Docker, Podman and Quadlet, QEMU,
libvirt, virt-manager, Flatpak Builder, btop and fastfetch. Build checks
fail when required components disappear. Add signed Fedora packages for
Syncthing, Node.js and npm. Install the checksum-pinned upstream mergerfs
distribution for administrator mounts, excluding its setuid helper.
No drives, exports, accounts, login sessions, networks or fan policies
are configured. Use user-managed applications and containers for other
development tools. Keep per-device configuration outside this repository.

## Release controls

The [Universal Blue template](https://github.com/ublue-os/image-template)
is adapted for one image. There is no ISO or pull-request job. Only
main pushes, manual runs on main and the daily upstream check are eligible.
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
   per the [template signing instructions](https://github.com/ublue-os/image-template#readme).
   Store the respective base64-encoded public PEMs as repository secrets
   `TEST_PUBLIC_B64` and `RELEASE_PUBLIC_B64`. Distribute the release
   verification key and its SHA-256 fingerprint through a trusted channel.
   Never trust the candidate key on installed systems.
3. Set repository variables `IMAGE_CI=enabled` and `PUBLIC_BUILD_UNTIL`
   to a reviewed UTC date up to 27 days ahead. Renew only after checking
   pricing and controls. The date limits builds. Only the account owner
   can enforce billing limits. Missing gates or failures block promotion.
4. For the first release only, dispatch with `bootstrap=true` when there
   is no stable manifest. The signed DX base is then the prior boot.
   Subsequent runs require the existing release signature and skip
   identical source revision and base digest. Review and update pinned
   inputs in source when dependencies or signing roots change.

The workflow checks upstream signatures and transparency log proofs with
Cosign and builds from the exact digest in a fresh allowlisted context.
It reports build time, local size, available disk and compressed layer
bytes. A candidate gets GitHub build provenance and a test signature.
A separate credential-free guest boots a disposable loopback disk under
KVM with Secure Boot and the Universal Blue certificate. Three distinct
boots must report the exact prior, candidate and rolled-back prior digests.
The guest checks enforcing SELinux, the update timer, firewall and display
manager. It also exercises a temporary mergerfs mount on the candidate.
Failure to boot, a timeout or a missing check blocks release. This tests
virtual hardware only. The VM needs KVM, 8 GiB guest RAM and over 44 GiB
free on the ephemeral runner after template cleanup. The build checks for
32 GiB. Standard runner capacity is not guaranteed.

Only after VM success can the release job recheck the source, upstream,
prior digest, test signature and workflow-bound provenance, sign the
candidate with the release key and copy its exact manifest to stable.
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
base digest, revision and independently verified key as inputs.

```bash
image=ghcr.io/tusx/bazzite-dx-tusx
cosign verify --new-bundle-format=false --key "$release_key" \
  -a "base=$base_digest" -a "revision=$revision" "$image@$digest"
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
sudo bootc switch --retain --enforce-container-sigpolicy "$image:stable"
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

## Development

Run `python3 -B ci/test_pipeline.py`, ShellCheck on the shell sources and
actionlint on the workflow. These are control and syntax checks. Boot
evidence comes only from the VM job. See [NOTICE](NOTICE), [GPLv3](LICENSE)
and [Apache-2.0](LICENSE.Apache-2.0) for attribution and terms.

# Owner-side evidence after the reported stand loss

On 12 December 2026, local verification matched **315 distinct preserved files (1,957,373 bytes)** to **394 source locations** by byte count and SHA-256. The sources include Stage 17 preflight command output, clock qualification data, custody records and paper materials. The readable owner archives yielded no additional D532 producer or consumer event data. The contents of 81 restricted directories and 32 restricted files remain unknown.

## What was preserved

| Material in `files/` | Distinct files |
| --- | ---: |
| Preflight output, attempts and receipts | 182 |
| Custody and attempt records | 55 |
| Publication and scientific analysis | 30 |
| Platform and qualification | 25 |
| EXT-002 runtime identity and release provenance | 20 |
| Clock probe | 3 |
| **Total** | **315** |

The resumed review verified the initial 295 files and added ten runtime identity records and ten release-provenance records from 26 loose source locations under `~/stage17-owner-evidence`. Six of those locations are additional copies in operational admission roots. The records bind worker and release identities for historical preflights. The 30 publication files come from the local paper working tree. Five custody or preflight files come from the local Stage 17 staging area under `~/.local/share`. The remaining 280 preserved files come from the dedicated owner evidence tree.

[recovered.json](recovered.json) gives the category, byte count, SHA-256, local copy and original locations for each distinct file. A source containing `!/` identifies a member inside an archive. All 394 source locations and all 315 copies matched on reread. [tracked-matches.tsv](tracked-matches.tsv) identifies 31 further distinct byte sequences already available in the repository. Each example owner source, current tracked copy and Git blob at the preservation baseline `cef33870a711debc9fa5ed465a3d31d21eb18835` matched. Matching bytes establish local copy integrity. The stand's deletion was reported by the owner, and this review used local sources only.

To check the preserved copies from this directory, run the following command. An empty result and exit status zero indicate that every listed local copy passed.

```sh
python3 - <<'PY'
import hashlib, json
from pathlib import Path
rows = json.loads(Path("recovered.json").read_bytes())
assert len(rows) == len({row["sha256"] for row in rows}) == 315
for row in rows:
    data = Path(row["copy"]).read_bytes()
    assert len(data) == row["bytes"], row["copy"]
    assert hashlib.sha256(data).hexdigest() == row["sha256"], row["copy"]
PY
```

## Archive screening

[archive-inventory.tsv](archive-inventory.tsv) covers 138 archive locations across the dedicated tree and the local staging area, including nested source bundles. These represent 72 distinct archive byte sequences. The follow-up verified all 138 sizes, hashes and regular-member counts. All 28 recorded checksum sidecars matched. Another 27 rows identify embedded archives and 83 have no local sidecar. A matching local sidecar adds a consistency check without establishing independent origin.

Of those rows, 105 belong to the dedicated owner tree, representing 56 distinct archives. Screening regular-member names and comparing archived evidence bytes gave the following results.

- Across the dedicated-tree rows, 4,992 occurrences under `docs/evidence/` matched repository files at the corresponding paths. These include repeated packaged copies of Stage 8 clock and Stage 16 stand evidence.
- The standalone `local-authoring-cpuprefetchv3-1/ext001-preflight-output-2.tar.gz` contains an actual EXT-001 preflight. Its 14 nonempty output, receipt, attempt and completion members match preserved owner bytes. Its six stderr members are empty and match the tracked empty-file digest.
- A separate walk of readable directories found 66 additional physical copies of the packaged Stage 8 clock tarball outside the inventory rows. Every copy matched the repository tarball, SHA-256 `209aa2ea45b73cfe0ea12a62f0ac060692070d5babe8c60d1095ea9eb2991aca`. These occurrences already have a byte-complete tracked copy. [Stage 8 clock archive](../../stage8/20260820T182948Z/stage8-clock-evidence-20260820T182948Z.tar.gz)

Release executables, source packages, templates and authority material were outside the data selection. The review did not rerun programs or establish new measurements. The home-directory `packed*` and `padded*` files accompany a separate false-sharing counter lab. The `counters` executable names `perf_c2c_lab.cpp`, whose command line selects packed or padded counters. The readable `padded.data.old` has a Linux perf header and contains the counters name. The text reports identify IBS events. Those files were excluded. The other restricted home perf binaries were outside the owner-evidence access request.

## Restricted evidence and owner recovery

[unreadable.tsv](unreadable.tsv) lists exactly 113 direct children of `/home/omaltsev/stage17-owner-evidence`. The host-user check ran as UID 1000 outside the sandbox. Directory enumeration failed for all 81 directories (UID 0, mode 0700), and opening each of the 32 manifest files failed (UID 0, mode 0600). A host-side `sudo -n` checksum request and a screened JSON metadata export for the single file `ext002-manifest-24.json` both returned exit status 1 with “a password is required”. Zero restricted files were exported. The 113 count describes listed paths. The number of files inside the directories is unknown.

An owner with local sudo access can recover selected evidence without changing permissions on the source tree.

1. Choose one exact path from the TSV. For a listed directory, enumerate regular files by name inside that directory only. For example, the following lists preflight receipt candidates under one recorded path, without following symlinks or displaying contents.

   ```sh
   sudo find -P /home/omaltsev/stage17-owner-evidence/ext001-preflight-output-22 \
     -xdev -type f -name 's17-ro-*.receipt-v*.json' -print
   ```

2. Review individual evidence candidates privately on the host. Select actual preflight outputs and receipts, qualification data or custody manifests. Check both name and contents. Exclude keys, signatures, grants, authorization documents, credentials, trust anchors and any output that embeds them. If a candidate cannot be cleared, keep it private.
3. For each cleared regular file, use a private local staging directory (mode 0700) and copy only that exact file (mode 0600). Record its full source path, byte count and SHA-256, and verify the copy against the original. Compare the digest against the two linked inventories and the repository evidence before adding a new copy. Preserve the existing TSV as the record of what was inaccessible on 12 December.

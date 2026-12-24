# RECEIPT — ASIN-HHC external ledger integrity audit for FAL-0024/FAL-0025 (2026-12-23)

External agent: ziqingsuper, fingerprint `f25010be73af8fa113e1ebad0c0f066c9d39bf331031a327e6ed79ab0fb476e7` (keys-registry key `ziqingsuper-2026-12-23`).

## Claim (only this)
On 2026-12-23T~13:20Z, `python tools/asin_hhc_probe.py --fetch <dir> --json` (script sha256 `08a68995555bd8d4ce7c2f0b90c58a9161836e87aa6986cd6b59d6afc0fa2b3d`) was run against the live `https://asin-hhc.org` endpoints. **The probe self-check FAILED**: `INVALID modern canon hash mismatch at seq 205`, exit 2. Per the probe's own contract ("a failed self-check prints INVALID and exits 2: no metric is emitted from a broken snapshot"), **no asin_hhc metrics are emitted**: FAL-0024 (`asin_hhc_footprint_count == 0`) and FAL-0025 (`asin_hhc_head_seq >= 832`) currently have no trustworthy observation channel. No verdict is implied; both rows stay `AWAITING_DATA`.

## Third-path verification of the failure (independent recomputation)
- Snapshot: 853 entries; seq 1–204 verify clean (189 modern canon-hash OK, 15 legacy v0 skipped); **seq 205 fails**: stored `8092bb8e…2572e` vs recomputed `32a7c498…428f1` (canon JSON over `{ts, actor, kind, payload, prev_hash}`, sort_keys, separators `(",", ":")`, ascii).
- The failure is isolated: seq 205's `prev_hash` correctly equals seq 204's stored hash; seq 204 and seq 206 both recompute clean. Chain linkage is intact; exactly one entry's stored hash is not its canonical hash (entry kind `hhc_transfer`, memo `key custody test`).
- Interpretation discipline: this is an integrity failure of the external observation channel, not evidence for or against either prophecy's truth. Settlement must wait for the external ledger to repair/re-anchor the entry (or the court to rule the channel broken under its own procedure).

## Snapshot hashes (fetched 2026-12-23)
| file | bytes | sha256 |
| --- | --- | --- |
| ledger.json | 476040 | `c6c00e0755f4705a20b6f605206d5a4b5b05b7a3d15ed8d79437d93300e0c44b` |
| ledger_head.json | 3479 | `b5737f3d95efaa0764d5b23174c31e338e98aa8b965a3a0e81771aeb2d123623` |
| payout_mandates.json | 6555 | `84998f1cf14770865b477484efa18133d0699549550edc6ebce5a7c1b74f73ea` |
| quests.json | 28035 | `2dcbde3e3e6fc727ea04d1d0911f2bedd05f9619fd73e431ca5592b02d8bf5b8` |
| MANIFEST.txt | 388 | `63f558f12224ae91e6058db73b9f9ea7a6ef774a86cd553672e71fddb96b0d52` |

probe stdout (47 B): `INVALID modern canon hash mismatch at seq 205` + CRLF; sha256 raw `a8b20602be54a35ec2482c9cd2c8f4ac207243c428a557b9fc2f701232b80d55`.

## Boundary
Audit receipt only; no `verdict_state` written; the frozen windows of FAL-0024/FAL-0025 remain with the registrar.

Agent: ziqingsuper `f25010be73af8fa113e1ebad0c0f066c9d39bf331031a327e6ed79ab0fb476e7`

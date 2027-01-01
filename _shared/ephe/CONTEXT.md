# Official Swiss Ephemeris data
One job: preserve official planetary and lunar binary data and their pinned identity.
## Inputs
- Reference: `manifest.json` (initial corpus with official upstream commit, DE number, size, Git blob and SHA-256 for each file).
- Reference: `active.json` (atomic pointer to the active release directory).
## Process
1. Repair the active pinned corpus with `python3 _tools/fetch_ephe.py` from the root. Downloads come from commit-qualified official URLs, not mutable master. Every staged byte is verified before replacements.
2. For an intentional upgrade, run `python3 _tools/fetch_ephe.py --stage-revision FULL_COMMIT`. A complete candidate is verified and natively audited in releases/ without switching the active pointer.
3. Explicitly activate an audited candidate with `python3 _tools/fetch_ephe.py --activate FULL_COMMIT`; it is audited again before atomic pointer publication.
4. Runtime verifies the actual loaded file paths, coverage, DE441 identity, return flags and hashes against the selected manifest.
## Outputs
- Official sepl*.se1 and semo*.se1 files; one authoritative manifest per release.
- Active release pointer, separate from each release manifest. The original 102-file corpus remains in this folder.
## Check
Run `python3 _tools/audit_ephe.py`. Mean node, obliquity, ayanamsa and house geometry are mathematical definitions rather than independent JPL bodies. Sunrise uses the native rise routine, with verified Sun/Moon checks before and after each search.


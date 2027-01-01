# Workspace utilities
One job: maintain and verify the workspace and official data.
## Inputs
- Reference: `../AGENTS.md`
- Reference: `../CONTEXT.md`
- Reference: `../_shared/ephe/CONTEXT.md`
## Process
1. Run `python3 -I _tools/links.py --skip raw` from root.
2. Run `python3 _tools/audit_ephe.py` to verify active official data.
3. Run `python3 _tools/fetch_ephe.py` to repair from the pinned revision; see the data shelf contract for explicit staging and activation.
4. Run `python3 _tools/build_tables.py` after a change in `tables/` or `specs/`. It copies the playbook's tables into the kernel's JSON file and needs PyYAML.
## Outputs
- Link and corpus audit results in verification folder.
## Check
Zero broken links, zero corpus failures.

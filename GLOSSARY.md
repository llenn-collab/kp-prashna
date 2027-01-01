# KP Prashna words in the code

The terms of KP itself are defined in [glossary.yaml](glossary.yaml) and the [playbook](PLAYBOOK.md). These are the words of the engine.

- **Judgment request:** the horary number, the moment with its offset, the place, the question, and the boundary choices.
- **Judgment sky:** the astronomical facts at the actual moment and place. They do not depend on the number. They include the actual ascendant and the sunrise.
- **Numbered ascendant:** the first point of one of the 249 rows. It sets the numbered cusps, not the moment.
- **Numbered cusp geometry:** the twelve Placidus cusps that follow from the numbered ascendant and the latitude.
- **Lord chain:** sign lord, star lord and sub lord of a point.
- **Kernel:** the part of the engine that holds the playbook's rules. It takes pinned inputs in whole numbers and reads no clock, file or ephemeris.
- **Port:** a place where the kernel is given facts from outside: the cast, the calendar, the sky, the transits.
- **Pinned inputs:** `inputs.json`. With them the kernel gives the same chart again without an ephemeris.
- **ChartState:** what the rules give for those inputs (K0.6).
- **DerivationTrace:** which clause gave each part (K0.7).
- **Provenance:** everything about a run that is not a result of the rules: file hashes, settings, sunrise, actual ascendant.
- **Official corpus:** the active pinned set of Swiss Ephemeris files with its manifest.

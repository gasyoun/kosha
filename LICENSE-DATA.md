_Created: 02-07-2026 · Last updated: 25-12-2026_

# License — data releases

The data this project builds and redistributes is **derived from upstream
sources whose licenses bind our releases**. The code license
([LICENSE.md](https://github.com/gasyoun/kosha/blob/main/LICENSE.md), CC BY-NC 4.0)
does **not** apply to data; each dataset inherits its upstream terms:

> **Changed on 24-12-2026.** Until then this file gave CC BY-SA 4.0 for all dictionary
> data, citing a repository-wide licence that `csl-orig` carried from 18-06-2026 to
> 04-12-2026. Each dictionary states its own terms in
> [`v02/<code>/<code>header.xml`](https://github.com/sanskrit-lexicon/csl-orig/tree/master/v02),
> and we now follow those headers. Releases up to `data-v0.6.0` and their Zenodo
> records still show the old label.
> [`data-v0.6.1`](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.1) (25-12-2026) publishes the 18 affected
> datasets again under the right licence; use that release.

| Component of a kosha data release | Upstream | License we inherit |
|---|---|---|
| Dictionary entries and anything holding their text, headwords, entry or sense lists, or markup (sense spans, rendered HTML, dumps, crosswalks) | [csl-orig](https://github.com/sanskrit-lexicon/csl-orig) / Cologne CDSL | **The licence in that dictionary's header.** CC BY-NC-SA 3.0 for 34 of 45, including MW, PWG, PW, SCH, AP90, BHS, MD, SKD and VCP. Different: PWKVN is CC BY 4.0; ABCH, ACPH, ACSJ, ARMH, LRV, NMMB and NYBJ are GNU GPL v3.0; LAN names both CC BY-NC-SA 3.0 and CC BY 4.0; FRI states none; AP (Apte 1957-59) carries a publisher's notice forbidding reproduction. Read on 24-12-2026 |
| Union headword spine | SanskritLexicography (own work over CDSL headwords) | CC BY-NC-SA 3.0 (derivative of CDSL headword lists) |
| Corpus frequency / attestation data | [DCS](https://github.com/OliverHellwig/sanskrit) (O. Hellwig) | CC BY 3.0 (per dcs website impressum); attribution required |
| Form→lemma glossary | own derivation over DCS + vidyut | CC BY-SA 4.0 for DCS-derived rows; vidyut data per its own terms (MIT-licensed project) |
| Scans | Cologne servers | linked, not redistributed |
| Bloomfield RV *pratīka* cross-reference (`bloomfield_pratika` column, `bloomfield_rv_citations.tsv`) | Marco Franceschini's digital edition of Bloomfield's *A Vedic Concordance* (Harvard Oriental Series 9, 1906) | **Public tier by direct written permission** — non-exclusive, worldwide, perpetual grant from Marco Franceschini (University of Bologna), covering all current and future kosha versions, no separate payment/approval required. Full grant text: [data/manifest/rights/franceschini_hos9_permission_2026-07-13.md](https://github.com/gasyoun/kosha/blob/main/data/manifest/rights/franceschini_hos9_permission_2026-07-13.md). Required citation (per the grantor's own request): "Digitization by Marco Franceschini (University of Bologna), of Maurice Bloomfield's *A Vedic Concordance* (Harvard Oriental Series 9, 1906). Used with permission." |

**Practical consequence:** the SQLite/database release assets hold Cologne
dictionary text, so they are published under **CC BY-NC-SA 3.0** with attribution
to the Cologne Digital Sanskrit Dictionaries (Univ. of Cologne; Funderburk, Malten
et al.), DCS (Hellwig), and this project. Files without dictionary data keep the
licence stated in their row of
[`datasets.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json),
mostly CC BY-SA 4.0. The *service code* is licensed separately in LICENSE.md.

Attribution block to ship with every data release:

> Gasuns Sanskrit Dictionary data release vX.Y.Z (CC BY-NC-SA 3.0).
> Dictionary source: Cologne Digital Sanskrit Dictionaries (CC BY-NC-SA 3.0),
> csl-orig commits per the `sources` table. Corpus statistics: Digital Corpus
> of Sanskrit, © Oliver Hellwig (CC BY 3.0). Compilation: Dr. Mārcis Gasūns.

_Created: 02-07-2026 · Last updated: 13-07-2026_

_Dr. Mārcis Gasūns_

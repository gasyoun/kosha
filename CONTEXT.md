# Domain Glossary — kosha

Canonical domain vocabulary for `kosha` across dictionary entries, sense inventories, segmentation, inflection, and lexicographic evaluation.

## Lexical & Entry Concepts

- **RawKey**: The exact headword string as encoded in a source dictionary (`key1`/`key2` in SLP1).
- **NormalizedKey**: The equivalence-class key produced by `form_key()` for strict headword/form matching without destructive length or sibilant folding.
- **Entry**: A single dictionary record identified by `{dict}.{L}` (dictionary code plus Cologne `L`-number).
- **EntryDivision**: A byte-anchored structural division inside an Entry body, identified as `{dict}.{L}.{senseN}` (where `senseN` is a within-entry division counter, not necessarily a printed sense number).

## Sense & Disambiguation Concepts

- **LexiconSense**: A semantic sense division of a lemma in the frequency/WSD layer, identified as `{lemma}#{mw_sense_ord}`. Distinct from `EntryDivision`.
- **WordSemTag**: One or more corpus sense annotations attached to a DCS token (`m_wordsem`), represented as a set of synset IDs rather than a single truncated ID.
- **Synset**: A WordNet/WordSem semantic node mapped to one or more `LexiconSense` units via `wn_to_mw_map`.

## Morphology, Roots & Generation

- **Pada**: A segmented word or compound constituent produced by sandhi/compound splitting.
- **Lemma**: The canonical citation stem/headword of an inflected or compounded `Pada`.
- **DhatuRoot**: An attested Sanskrit verbal root (e.g. from Whitney's *Roots* or the Cologne–vidyut dhātu crosswalk), distinct from an unverified surface substring.
- **LexicographicArticle**: A structured dictionary article (gloss, examples, citations, inferred root) evaluated against frozen Cologne gold and an attested citation inventory.

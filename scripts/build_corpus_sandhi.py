#!/usr/bin/env python
"""Corpus-wide sandhi sweep — roadmap Phase 2 (H899 / H901 / H1492).

Runs the validated DCS sandhi inducer (method A, 96.3 % Gītā-gold frequency-mass
coverage — see scripts/score_gita_gold.py) across a curated pedagogical text set,
in learner-difficulty order, and builds:

  * per-text  data/sandhi/<id>_sandhi.tsv     (== gita_sandhi.tsv schema)
  * merged    data/sandhi/corpus_sandhi.tsv   global frequency ranks across texts
      columns: rule · category · global_count · global_pct · n_texts ·
               top_texts · examples

The merged table is the pedagogy backbone: "learn these N junctions to read X %
of the corpus." Rules are ranked by total attestation; `top_texts` shows where
each is most frequent.

The Bhagavadgītā is not a standalone DCS text — it lives inside the Mahābhārata
as book-6 chapters relabelled `MBh, 6, BhaGī 1…18` — so texts are specified by an
explicit file glob, not just a directory.

Public/MIT, credit Dr. Mārcis Gasūns. Usage: python scripts/build_corpus_sandhi.py
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import dcs_sandhi_induce as ind

DCS = Path("C:/Users/user/Documents/GitHub/dcs-conllu/files")
OUT = ROOT / "data" / "sandhi"

# curated pedagogical set, learner-difficulty order (dir, glob, id, label)
#
# Phase 2b (H901) broadens this from H900's 8-text base toward corpus-wide
# global frequency ranks: + Rāmāyaṇa, + kāvya (Kirātārjunīya, Kumārasaṃbhava,
# Meghadūta, Buddhacarita), + more readers (Daśakumāracarita,
# Bhāratamañjarī), + śataka/nīti sets (Śatakatraya, Bhallaṭaśataka), and the
# **full** Mahābhārata (replacing the old BhaGī-only glob below -- the Gītā's
# own 18 chapters are already inside the full-corpus sweep, so keeping a
# separate narrow-glob row would double-count those tokens in the global
# merged table). Raghuvaṃśa/Bhaṭṭikāvya/Śakuntalā/Pañcatantra were candidates
# per the roadmap but are not present in this DCS export -- omitted, not
# silently skipped.
#
# Phase 2c (H1492) closes the last process-order tier: Śāstra / commentary.
# Curated pedagogical core (not the full rasaśāstra/āyurveda-dipikā flood
# in dcs-conllu): six darśana cores + major bhāṣyas, dharma/artha/kāma
# śāstra, vyākaraṇa + Nirukta + Amarakośa, alaṅkāra (Nāṭyaśāstra,
# Kāvyādarśa), two medical saṃhitās, and two Buddhist commentary witnesses.
# Directory names match dcs-conllu/files/ exactly (Unicode).
#
# Scale note: the handoff worried the full Mahābhārata (~2,000 files) would
# need a parvan/`--limit` sample gate. Measured directly instead of assumed:
# 300 MBh files induced in ~30 s (~10 files/s) -- the full ~1,995-file corpus
# runs in a few minutes on one machine, well within a normal session. No
# sampling gate was needed; if this script's runtime becomes a real problem
# later, add one then.
TEXTS = [
    # --- H900 / H901 base (17) ---
    ("Hitopadeśa", "*.conllu", "hitopadesa", "Hitopadeśa"),
    ("Vetālapañcaviṃśatikā", "*.conllu", "vetalapancavimsatika", "Vetālapañcaviṃśatikā"),
    ("Śukasaptati", "*.conllu", "sukasaptati", "Śukasaptati"),
    ("Amaruśataka", "*.conllu", "amarusataka", "Amaruśataka"),
    ("Aṣṭāvakragīta", "*.conllu", "astavakragita", "Aṣṭāvakragīta"),
    ("Gītagovinda", "*.conllu", "gitagovinda", "Gītagovinda"),
    ("Kathāsaritsāgara", "*.conllu", "kathasaritsagara", "Kathāsaritsāgara"),
    ("Buddhacarita", "*.conllu", "buddhacarita", "Buddhacarita"),
    ("Kumārasaṃbhava", "*.conllu", "kumarasambhava", "Kumārasaṃbhava"),
    ("Kirātārjunīya", "*.conllu", "kiratarjuniya", "Kirātārjunīya"),
    ("Meghadūta", "*.conllu", "meghaduta", "Meghadūta"),
    ("Daśakumāracarita", "*.conllu", "dasakumaracarita", "Daśakumāracarita"),
    ("Bhāratamañjarī", "*.conllu", "bharatamanjari", "Bhāratamañjarī"),
    ("Śatakatraya", "*.conllu", "satakatraya", "Śatakatraya"),
    ("Bhallaṭaśataka", "*.conllu", "bhallatasataka", "Bhallaṭaśataka"),
    ("Rāmāyaṇa", "*.conllu", "ramayana", "Rāmāyaṇa"),
    ("Mahābhārata", "*.conllu", "mahabharata", "Mahābhārata (full, incl. Bhagavadgītā)"),
    # --- H1492 Phase 2c: Śāstra / commentary (24) ---
    # darśana cores + bhāṣyas
    ("Yogasūtra", "*.conllu", "yogasutra", "Yogasūtra"),
    ("Yogasūtrabhāṣya", "*.conllu", "yogasutrabhasya", "Yogasūtrabhāṣya"),
    ("Nyāyasūtra", "*.conllu", "nyayasutra", "Nyāyasūtra"),
    ("Nyāyabhāṣya", "*.conllu", "nyayabhasya", "Nyāyabhāṣya"),
    ("Sāṃkhyakārikā", "*.conllu", "samkhyakarika", "Sāṃkhyakārikā"),
    ("Sāṃkhyatattvakaumudī", "*.conllu", "samkhyatattvakaumudi", "Sāṃkhyatattvakaumudī"),
    ("Vaiśeṣikasūtra", "*.conllu", "vaisesikasutra", "Vaiśeṣikasūtra"),
    ("Mīmāṃsāsūtrabhāṣya", "*.conllu", "mimamsasutrabhasya", "Mīmāṃsāsūtrabhāṣya"),
    ("Tarkasaṃgraha", "*.conllu", "tarkasamgraha", "Tarkasaṃgraha"),
    ("Sarvadarśanasaṃgraha", "*.conllu", "sarvadarsanasamgraha", "Sarvadarśanasaṃgraha"),
    # dharma / artha / kāma
    ("Manusmṛti", "*.conllu", "manusmrti", "Manusmṛti"),
    ("Yājñavalkyasmṛti", "*.conllu", "yajnavalkyasmrti", "Yājñavalkyasmṛti"),
    ("Arthaśāstra", "*.conllu", "arthasastra", "Arthaśāstra"),
    ("Kāmasūtra", "*.conllu", "kamasutra", "Kāmasūtra"),
    # vyākaraṇa / nirukta / kośa
    ("Aṣṭādhyāyī", "*.conllu", "astadhyayi", "Aṣṭādhyāyī"),
    ("Kāśikāvṛtti", "*.conllu", "kasikavrtti", "Kāśikāvṛtti"),
    ("Nirukta", "*.conllu", "nirukta", "Nirukta"),
    ("Amarakośa", "*.conllu", "amarakosa", "Amarakośa"),
    # alaṅkāra
    ("Nāṭyaśāstra", "*.conllu", "natyasastra", "Nāṭyaśāstra"),
    ("Kāvyādarśa", "*.conllu", "kavyadarsa", "Kāvyādarśa"),
    # medical saṃhitā (canonical pair; skips the rasaśāstra flood)
    ("Carakasaṃhitā", "*.conllu", "carakasamhita", "Carakasaṃhitā"),
    ("Suśrutasaṃhitā", "*.conllu", "susrutasamhita", "Suśrutasaṃhitā"),
    # Buddhist commentary witnesses
    ("Abhidharmakośabhāṣya", "*.conllu", "abhidharmakosabhasya", "Abhidharmakośabhāṣya"),
    ("Prasannapadā", "*.conllu", "prasannapada", "Prasannapadā"),
]


def write_per_text(tsv, counts, examples):
    total = sum(counts.values())
    with open(tsv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["rule", "category", "count", "pct", "examples"])
        for rule, n in counts.most_common():
            w.writerow([rule, ind.categorise(rule), n,
                        round(100.0 * n / total, 2) if total else 0,
                        " · ".join(examples[rule])])


def main():
    inputs = [
        (tid, label, sorted((DCS / directory).glob(pattern)))
        for directory, pattern, tid, label in TEXTS
    ]
    if not any(files for _, _, files in inputs):
        sys.exit(f"no matching DCS corpus files under {DCS}; sandhi outputs unchanged")

    OUT.mkdir(parents=True, exist_ok=True)
    global_count = Counter()
    per_text_count = defaultdict(dict)   # rule -> {text_id: n}
    global_ex = defaultdict(list)
    summary = []

    for tid, label, files in inputs:
        if not files:
            print("skip (no files): %s" % label)
            continue
        counts, examples, st, _fl, _dbg = ind.induce_from_files(files)
        write_per_text(OUT / ("%s_sandhi.tsv" % tid), counts, examples)
        total = sum(counts.values())
        summary.append((label, len(files), total, len(counts)))
        for rule, n in counts.items():
            global_count[rule] += n
            per_text_count[rule][label] = n
            if len(global_ex[rule]) < 4 and examples.get(rule):
                global_ex[rule].append(examples[rule][0])
        print("  %-24s %3d files · %5d events · %4d rules" % (label, len(files), total, len(counts)))

    gtotal = sum(global_count.values())
    merged = OUT / "corpus_sandhi.tsv"
    with open(merged, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["rule", "category", "global_count", "global_pct", "n_texts",
                    "top_texts", "examples"])
        for rule, n in global_count.most_common():
            tops = sorted(per_text_count[rule].items(), key=lambda kv: -kv[1])[:3]
            top_texts = ", ".join("%s(%d)" % (t, c) for t, c in tops)
            w.writerow([rule, ind.categorise(rule), n,
                        round(100.0 * n / gtotal, 2) if gtotal else 0,
                        len(per_text_count[rule]), top_texts,
                        " · ".join(global_ex[rule])])

    cat = Counter()
    for rule, n in global_count.items():
        cat[ind.categorise(rule)] += n
    cum = 0
    top_for_80 = 0
    for _rule, n in global_count.most_common():
        cum += n
        top_for_80 += 1
        if cum >= 0.8 * gtotal:
            break

    print("\n=== corpus sandhi merged ===")
    print("texts swept:   %d" % len(summary))
    print("total events:  %d" % gtotal)
    print("distinct rules: %d" % len(global_count))
    print("categories:", dict(cat.most_common()))
    print("pedagogy: the top %d rules cover 80%% of all corpus sandhi occurrences" % top_for_80)
    print("wrote", merged)
    print("\ntop 15 corpus rules:")
    for rule, n in global_count.most_common(15):
        print("  %-16s %-18s %5d  %5.1f%%  (%d texts)"
              % (rule, ind.categorise(rule), n, 100.0 * n / gtotal, len(per_text_count[rule])))


if __name__ == "__main__":
    main()

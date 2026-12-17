// Integration test: the static data path the UI actually uses, exercised
// against the committed demo shards (docs/inflect/data/) — no mocks of the data
// itself, only a fetch() shim that maps URLs to files on disk. This is the
// static half of K2b-2; the API half is covered by tests/test_paradigms.py.
import { describe, it, expect, beforeAll, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { pagesFile } from '../../test/pages-file.js';

beforeAll(() => {
  vi.stubGlobal('window', {}); // no KOSHA_API -> static path
  vi.stubGlobal('fetch', async (url) => {
    try {
      const text = readFileSync(pagesFile(url), 'utf8');
      return { ok: true, status: 200, json: async () => JSON.parse(text) };
    } catch {
      return { ok: false, status: 404 };
    }
  });
});

// import AFTER the window stub so `const API = window.KOSHA_API ?? null` is null.
let ds;
beforeAll(async () => { ds = await import('./datasource.js'); });

describe('forward paradigm (static)', () => {
  it('retains every (voice, tense, person, number, form) in the published gam concordance', async () => {
    const source = readFileSync(pagesFile('../../concordance/morphology/data/kwic_g_1.js'), 'utf8');
    // The concordance wraps JSON in a single registration call. Read it as data.
    const payload = JSON.parse(source.match(/^window\.MORPH_ADD\("g_1", (.+)\);$/m)[1]);
    const expected = payload.gam.vrb.map(c => [c.v, c.te, c.p, c.n, c.f].join(':'));
    const actual = [];
    const p = await ds.getParadigm('gam');
    for (const m of p.models)
      for (const [v, tenses] of Object.entries(m.vcells))
        for (const [te, persons] of Object.entries(tenses))
          for (const [person, numbers] of Object.entries(persons))
            for (const [n, forms] of Object.entries(numbers))
              for (const f of forms) actual.push([v, te, person, n, f].join(':'));
    expect(actual.sort()).toEqual(expected.sort());
    expect(actual.length).toBe(180);
  });

  it('renders the rAma m_a grid from the committed shard', async () => {
    const p = await ds.getParadigm('rAma');
    expect(p.lemma_iast).toBe('rāma');
    const m_a = p.models.find((m) => m.model === 'm_a');
    expect(m_a.cells.nom.sg).toEqual(['rAmaH']);
    expect(m_a.cells.instr.sg).toEqual(['rAmeRa']);
  });
});

describe('reverse analyze (static, stages 1-2)', () => {
  it('resolves bhagavān -> bhagavat with provenance', async () => {
    const r = await ds.analyzeForm('BagavAn');
    expect(r.resolved_by).toBe('inflections');
    expect(r.lemmas.map((l) => l.lemma_iast)).toContain('bhagavat');
  });
  it('resolves the ambiguous dharmakṣetre to dharmakṣetra', async () => {
    const r = await ds.analyzeForm('Darmakzetre');
    expect(r.lemmas.map((l) => l.lemma_iast)).toContain('dharmakṣetra');
    expect(r.analyses.length).toBeGreaterThan(1); // genuine case ambiguity
  });
  it('reports honest static miss for a segmentation-only form', async () => {
    const r = await ds.analyzeForm('tattvamasi'); // needs vidyut segmentation
    expect(r.resolved_by).toBeNull();
    expect(r.segmentation_available).toBe(false);
  });
});

describe('entry cross-link (static card)', () => {
  it('loads dictionary entries for a stem', async () => {
    const entries = await ds.getEntry('BU'); // bhū, has a committed card
    expect(entries.length).toBeGreaterThan(0);
    expect(entries[0]).toHaveProperty('rendered_html');
  });
});

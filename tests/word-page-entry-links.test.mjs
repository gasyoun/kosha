// Run with: node --test tests/word-page-entry-links.test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const template = readFileSync(new URL('../app/word_page.py', import.meta.url), 'utf8');
const pageHtml = readFileSync(new URL('../w/gam.html', import.meta.url), 'utf8');
const pageJs = template.match(/PAGE_JS = """\n([\s\S]*?)\n"""/)[1];
const pageCss = template.match(/PAGE_CSS = """\n([\s\S]*?)\n"""/)[1];
const mw = 'e-mw-63409', apte = 'e-ap90-12317', mw2 = 'e-mw-63409.1';

function fixture(hash, language = 'ru-RU') {
  const location = { hash };
  const attrs = (a = {}) => ({
    setAttribute: (k, v) => { a[k] = v; },
    getAttribute: k => a[k],
    classList: { toggle() {}, remove() {} },
  });
  const tab = (key, value) => attrs({ [key]: value });
  const dictLang = { mw: 'en', ap90: 'en', pwg: 'de', pwg_ru: 'ru', mw_ru: 'ru' };
  const tabs = Object.keys(dictLang).map(d => tab('data-dict', d));
  const langs = ['en', 'de', 'ru', 'all'].map(l => tab('data-lang', l));
  const bars = langs.slice(0, 3).map(l => ({
    ...l, querySelector: () => tabs.find(t => dictLang[t.getAttribute('data-dict')] === l.getAttribute('data-lang')),
  }));
  const panels = Object.keys(dictLang).map(d => attrs({ 'data-dict': d, 'data-lang': dictLang[d] }));
  const page = { ...attrs({ 'data-lang': 'en' }), querySelector: () => langs, contains: p => panels.includes(p) };
  const root = attrs({ 'data-view': 'gloss' });
  const scrolls = [];
  const targets = Object.fromEntries([[mw, 'mw'], [mw2, 'mw'], [apte, 'ap90']].map(([id, dict]) => {
    const panel = panels.find(p => p.getAttribute('data-dict') === dict);
    return [id, {
      matches: s => s === '.dict-entry[id]',
      closest: s => s === '.dict-panel' ? panel : null,
      scrollIntoView: () => {
        assert.equal(panel.hidden, false, 'reveal the panel before scrolling');
        scrolls.push(id);
      },
    }];
  }));
  let onHash;
  const window = { location, addEventListener: (name, fn) => {
    assert.equal(name, 'hashchange'); onHash = fn;
  } };
  const document = {
    documentElement: root,
    getElementById: id => targets[id],
    querySelector: s => s === '.word-page' ? page
      : bars.find(b => s === '.dict-tabs[data-lang="' + b.getAttribute('data-lang') + '"]'),
    querySelectorAll: s => ({
      '.lang-tabs .tab': langs, '.dict-tabs .tab': tabs, '.dict-tabs': bars, '.dict-panel': panels,
    }[s] || []).map(item => Object.assign(item, { addEventListener() {} })),
  };
  vm.runInNewContext(pageJs, { document, window, navigator: { language } });
  return {
    change(hash) { location.hash = hash; onHash?.(); },
    selected() { return [langs.find(x => x.getAttribute('aria-selected') === 'true')?.getAttribute('data-lang'),
      tabs.find(x => x.getAttribute('aria-selected') === 'true')?.getAttribute('data-dict')]; },
    mode: root.getAttribute('data-view'), scrolls,
  };
}

test('published gam carries exact anchors and the shared JS/CSS', () => {
  const panels = new Map(Array.from(
    pageHtml.matchAll(/<section class="dict-panel"[^>]*data-dict="([^"]+)"[^>]*>([\s\S]*?)<\/section>/g),
    m => [m[1], m[2]],
  ));
  assert.ok(panels.get('mw')?.includes('id="' + mw + '"'));
  assert.ok(panels.get('ap90')?.includes('id="' + apte + '"'));
  assert.ok(pageHtml.includes(pageJs) && pageHtml.includes(pageCss));
  assert.equal((pageCss.match(/\.dict-entry:not\(:first-child\):not\(:target\)\{display:none\}/g) || []).length, 2);
});

test('a cold Apte link overrides the default locale without changing the view', () => {
  const f = fixture('#' + apte);
  assert.deepEqual(f.selected(), ['en', 'ap90']);
  assert.deepEqual(f.scrolls, [apte]);
  assert.equal(f.mode, 'gloss');
});

test('hash changes reveal the precise MW entry; invalid hashes do not change tabs', () => {
  const f = fixture('#' + apte);
  f.change('#e-mw-63409%2E1'); // Periods are part of the dictionary ID.
  assert.deepEqual(f.selected(), ['en', 'mw']);
  assert.deepEqual(f.scrolls, [apte, mw2]);
  f.change('#' + mw);
  f.change('#missing');
  f.change('#%E0%A4');
  assert.deepEqual(f.selected(), ['en', 'mw']);
  assert.deepEqual(f.scrolls, [apte, mw2, mw]);
});

test('without a matching entry, preserve normal locale defaults', () => {
  const f = fixture('#missing');
  assert.deepEqual(f.selected(), ['ru', 'pwg_ru']);
  assert.deepEqual(f.scrolls, []);
});

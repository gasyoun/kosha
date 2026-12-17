/** @vitest-environment node */
import { readFileSync } from 'node:fs';
import { JSDOM, ResourceLoader } from 'jsdom';
import { expect, it, vi } from 'vitest';

const html = readFileSync(new URL('../../colocation/index.html', import.meta.url), 'utf8');
const columns = { pwg: ['1-0001', '1-0004'], mw: ['1,1', '2,3'], ap90: ['1a', '2a'] };

function browser() {
  const pending = new Map();
  class Dictionaries extends ResourceLoader {
    fetch(url, { element }) {
      const dict = /\/data\/(pwg|mw|ap90)\.js$/.exec(url)?.[1];
      if (!dict) return null;
      // Chrome loads dynamically inserted scripts independently. jsdom needs
      // the attribute set to exercise out-of-order loads the same way.
      element.setAttribute('async', '');
      const request = new Promise(resolve => pending.set(dict, resolve));
      request.abort = () => pending.delete(dict);
      return request;
    }
  }
  const dom = new JSDOM(html, {
    url: 'https://example.test/kosha/colocation/', runScripts: 'dangerously',
    resources: new Dictionaries(),
    beforeParse(window) { window.Element.prototype.scrollIntoView = () => {}; },
  });
  const { window } = dom;
  const { document } = window;
  return {
    document, window,
    choose(dict) { document.querySelector(`[data-d="${dict}"]`).click(); },
    load(dict) {
      const data = {
        leaves: columns[dict].map((c, i) => ({
          p: i + 1, cols: [{ c, words: i ? [{ slp1: 'aMSu', iast: 'aṃśu' }] : [] }],
        })),
        index: Object.fromEntries(columns[dict].map((c, i) => [c, i])),
      };
      const resolve = pending.get(dict);
      expect(resolve).toBeTypeOf('function');
      const script = document.querySelector(`script[src="data/${dict}.js"]`);
      const loaded = new Promise(done => script.addEventListener('load', done, { once: true }));
      resolve(Buffer.from(`window.COLOC_DATA.${dict} = ${JSON.stringify(data)};`));
      pending.delete(dict);
      return loaded;
    },
    type(word) {
      const input = document.querySelector('#q');
      input.value = word;
      input.dispatchEvent(new window.Event('input', { bubbles: true }));
    },
    result() { return document.querySelector('.results a'); },
    close() { window.close(); },
  };
}

async function openFirstResult(app, dict) {
  await vi.waitFor(() => expect(app.result()?.textContent).toBe(`aṃśu (${columns[dict][1]})`));
  app.result().click();
  expect(app.window.location.hash).toBe(`#${dict}/${encodeURIComponent(columns[dict][1])}`);
  expect(app.document.querySelector('.w.hl')?.textContent).toBe('aṃśu');
}

it('replaces the old matches with results from the selected dictionary', async () => {
  const app = browser();
  try {
    app.load('pwg');
    await vi.waitFor(() => expect(app.window.location.hash).toBe('#pwg/1-0001'));
    app.type('aṃśu');
    await openFirstResult(app, 'pwg');

    for (const dict of ['ap90', 'mw']) {
      app.choose(dict);
      expect(app.result()?.textContent).toBeUndefined(); // no stale links while loading
      expect(app.document.querySelector('#q').value).toBe('aṃśu');
      app.load(dict);
      await openFirstResult(app, dict);
    }
  } finally {
    app.close();
  }
});

it('ignores a late dictionary response after a faster switch and selection', async () => {
  const app = browser();
  try {
    app.load('pwg');
    await vi.waitFor(() => expect(app.window.location.hash).toBe('#pwg/1-0001'));
    app.type('aṃśu');
    app.choose('ap90');
    app.choose('mw');
    app.load('mw');
    await openFirstResult(app, 'mw');

    await app.load('ap90');
    expect(app.result()?.textContent).toBe('aṃśu (2,3)');
    expect(app.window.location.hash).toBe('#mw/2%2C3');
    expect(app.document.querySelector('.w.hl')?.textContent).toBe('aṃśu');
  } finally {
    app.close();
  }
});

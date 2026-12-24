// @vitest-environment node
import { readFileSync } from 'node:fs';
import { JSDOM } from 'jsdom';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';

const page = readFileSync(
  new URL('../../reading/vocabulary/drills/index.html', import.meta.url), 'utf8'
);
const scriptTag = /<script>([\s\S]*?)<\/script>/.exec(page);
const items = [
  {id: '1', type: 'recognition', rank: 19, prompt: 'first question', answer: 'A', choices: ['A', 'B']},
  {id: '2', type: 'recall', rank: 250, prompt: 'second question', answer: 'B', choices: ['B', 'A']},
];

let window;
const $ = (selector) => window.document.querySelector(selector);

function selectFilter(id, value) {
  const select = $(id);
  select.value = value;
  select.dispatchEvent(new window.Event('change', { bubbles: true }));
}

beforeEach(() => {
  vi.useFakeTimers();
  ({window} = new JSDOM(page.replace(scriptTag[0], ''), {runScripts: 'outside-only'}));
  window.Math.random = () => 0.999; // Keep the fixture in order.
  window.setTimeout = globalThis.setTimeout;
  window.clearTimeout = globalThis.clearTimeout;
  window.eval(scriptTag[1].replace(
    /^const ALL_ITEMS = .+;$/m, () => 'const ALL_ITEMS = ' + JSON.stringify(items) + ';'
  ));
});

afterEach(() => {
  window.close();
  vi.useRealTimers();
});

it.each([
  ['restarting', () => $('#restart').click(), 'first question', 2],
  ['changing the type filter', () => selectFilter('#typeFilter', 'recall'), 'second question', 1],
  ['changing the rank filter', () => selectFilter('#rankFilter', '200'), 'first question', 1],
])('keeps the first card after %s during answer feedback', (_label, reset, prompt, loaded) => {
  $('#card .opt').click();
  vi.advanceTimersByTime(300);
  reset();
  expect($('#card .q')?.textContent).toBe(prompt);

  vi.advanceTimersByTime(400); // The previous round's timer would fire now.
  expect($('#card .q')?.textContent).toBe(prompt);
  expect($('#score').textContent).toBe(`0 / 0 (${loaded} loaded)`);
});

it('advances once after feedback when the round is not reset', () => {
  $('#card .opt').click();
  vi.advanceTimersByTime(699);
  expect($('#card .q').textContent).toBe('first question');

  vi.advanceTimersByTime(1);
  expect($('#card .q').textContent).toBe('second question');
  expect($('#score').textContent).toBe('1 / 1 (2 loaded)');
});

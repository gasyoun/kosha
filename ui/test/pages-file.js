import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

// Serve the checkout like a repository-root Pages site. Do not remap data
// paths individually: that used to hide requests to nonexistent directories.
const entry = new URL('https://example.test/kosha/docs/inflect/');
const repo = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');

export function pagesFile(request) {
  const url = new URL(request, entry);
  if (url.origin !== entry.origin || !url.pathname.startsWith('/kosha/'))
    throw new Error(`Unexpected Pages URL: ${url}`);
  return resolve(repo, url.pathname.slice('/kosha/'.length));
}

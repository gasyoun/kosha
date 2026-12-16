- **Reading page generators (#216).** Custom `--corpus` input for the sandhi
  reference and custom `--source` input for vocabulary drills now require
  a separate `--out FILE`. This prevents previews from replacing the checked-in
  pages. Default builds retain their existing destinations.

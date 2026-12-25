# The site of DaemoxCP

The pages at <https://daemoxcp.github.io>, in English and in Italian: what [DaemoxCP Web](https://github.com/DaemoxCP/DaemoxCP-web)
and [DaemoxCP Mail](https://github.com/DaemoxCP/DaemoxCP-mail) do, how they look and how they are installed.

- `texts/en.py`, `texts/it.py`: the words, with the same shape in the two languages.
- `texts/guides/`: the installation guides, step by step, one file for each language; a command that differs between the two
  stops the build.
- `texts/screens/`: the windows of FreeBSD 15.2's installer, taken from a real installation.
- `build.py`: writes the pages, `sitemap.xml` and `robots.txt` into `docs/`, which GitHub Pages serves.
- `texts/dates.json`: when each guide was written and when its words last changed. `build.py` keeps it: a guide whose words are
  not the ones of the last time takes today's date, in its own language. Never written by hand.
- `docs/assets/`: the style and two small scripts, the choice between light and dark and how long ago a guide was changed. Nothing
  is loaded from other sites.

```
python3 build.py                                                  # the pages alone
python3 build.py <DaemoxCP-web>/docs <DaemoxCP-mail>/docs         # the pictures too (needs cwebp and ImageMagick)
```

Created by Pietro Giuseppe D'Amico.

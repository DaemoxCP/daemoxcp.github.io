# The site of DaemoxCP

The pages at <https://daemoxcp.github.io>, in English and in Italian: what [DaemoxCP Web](https://github.com/DaemoxCP/DaemoxCP-web)
and [DaemoxCP Mail](https://github.com/DaemoxCP/DaemoxCP-mail) do, how they look and how they are installed.

- `texts/en.py`, `texts/it.py`: the words, with the same shape in the two languages.
- `build.py`: writes the pages, `sitemap.xml` and `robots.txt` into `docs/`, which GitHub Pages serves.
- `docs/assets/site.css`: the style. No scripts, and nothing loaded from other sites.

```
python3 build.py                                                  # the pages alone
python3 build.py <DaemoxCP-web>/docs <DaemoxCP-mail>/docs         # the pictures too (needs cwebp and ImageMagick)
```

Created by Pietro Giuseppe D'Amico.

# dhanush788.github.io

Personal portfolio — [dhanush.lymsta.com](https://dhanush.lymsta.com)

## Layout

```
index.html              the whole site (no build step, no dependencies)
404.html                not-found page
scripts/sync_writing.py from the Medium feed into index.html
og/card.html            source for the social preview image
og.png                  1200x630 preview, served to LinkedIn/X/WhatsApp
resume/resume.tex       résumé source
resume.pdf              compiled by CI, served at /resume.pdf
CNAME                   custom domain
```

## Editing

`index.html` is self-contained — markup, CSS and a small theme script in one
file, about 12 KB. Change the content, commit to `main`, and GitHub Pages
redeploys in ~60 seconds.

Colours live in the `:root` and `html[data-theme="dark"]` blocks at the top of
the `<style>` element. The theme control cycles System → Light → Dark and
remembers the choice in `localStorage`.

## Résumé

Edit `resume/resume.tex` and push. The
[workflow](.github/workflows/resume.yml) compiles it with `pdflatex` and
commits the result to `resume.pdf` at the repo root, so the download button
always serves the current version. Run it manually from the Actions tab with
**Build resume PDF → Run workflow**.

## Social preview

`og.png` is what LinkedIn, X, Slack and WhatsApp show when the link is shared.
It is a screenshot of `og/card.html`, so it stays in the same typeface as the
masthead. Regenerate after editing the card:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --window-size=1200,630 --virtual-time-budget=6000 \
  --screenshot=og.png og/card.html
```

Then re-scrape the URL in the [LinkedIn Post Inspector](https://www.linkedin.com/post-inspector/)
so the old preview is dropped from their cache.

## Writing

The Writing section is generated from the Medium RSS feed into plain HTML between the
`WRITING:START` / `WRITING:END` markers in `index.html`, so the posts are crawlable text rather
than a client-side fetch. [A workflow](.github/workflows/writing.yml) refreshes it every Monday
and commits only when something changed.

```bash
python3 scripts/sync_writing.py --dry-run   # preview
python3 scripts/sync_writing.py             # rewrite the section in place
```

Edit `MAX_POSTS` to show more, or `TAG_CASE` when Medium invents a tag that title-cases badly.

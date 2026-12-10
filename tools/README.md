# tensamo.com

Static one-page site: `index.html` (inline CSS, no JavaScript, no external requests), `404.html`,
`favicon.ico`, `apple-touch-icon.png`, `robots.txt`, `sitemap.xml`, and `assets/` (logo SVGs, favicon SVG, `og.png` social card).

- Edit copy directly in `index.html`.
- Rebuild logos, favicons and the social card from the brand source: `tools/build_assets.sh`
  (macOS; needs Google Chrome, fontTools and Pillow; reads `~/runix/tensamo-brand/source/gen2.py`).
  The wordmark is Avenir Next Demi Bold Italic converted to outlines, so no font file is shipped.
- Preview locally: `python3 -m http.server 8766 --directory ~/runix/tensamo-site`, then open http://localhost:8766.

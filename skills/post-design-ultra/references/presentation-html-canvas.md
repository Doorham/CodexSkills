# HTML/CSS/SVG presentation canvas

Use for browser-native presentations, fixed canvases, interactive explanation, browser PDF, or exact HTML/SVG typography.

## Contract

- Define whether the deck is fixed-canvas or responsive.
- A fixed slide must fit the viewport without internal scrolling.
- Preserve formal text as HTML or SVG text.
- Define navigation, focus, reduced motion, and presenter notes when interaction exists.
- Set density and minimum type sizes before authoring.
- Split a slide instead of hiding overflow.

## Export

Wait for fonts and assets, render every slide at the declared viewport, verify PNG/PDF dimensions, and compare browser output at thumbnail and full size. Use a contact sheet for deck rhythm.

Before export, every fixed-canvas page must publish a machine-readable preflight marker. After activating the requested slide and waiting for fonts, check all visible descendants against the viewport and append a hidden `#preflight-result` element whose text begins with `PREFLIGHT:` followed by one-line JSON:

```html
<script>
window.addEventListener('load', async () => {
  await document.fonts.ready;
  const outside = [];
  document.querySelectorAll('.slide.active *').forEach((element) => {
    const box = element.getBoundingClientRect();
    if (box.width === 0 && box.height === 0) return;
    if (box.left < -0.5 || box.top < -0.5 || box.right > innerWidth + 0.5 || box.bottom > innerHeight + 0.5) {
      outside.push(element.id || String(element.className).slice(0, 60) || element.tagName);
    }
  });
  const result = document.createElement('pre');
  result.id = 'preflight-result';
  result.hidden = true;
  result.textContent = 'PREFLIGHT:' + JSON.stringify({
    slide: Number(new URLSearchParams(location.search).get('slide') || 1),
    status: outside.length ? 'FAIL' : 'PASS',
    outside
  });
  document.body.appendChild(result);
});
</script>
```

`scripts/render_html_canvas.ps1` requires this marker by default and refuses to render when it reports overflow. Use `-PreflightMode optional` only for diagnosis of legacy HTML, and record that downgrade; do not use it to claim QA passed.

HTML does not imply PowerPoint editability. If PPTX is requested, choose image packaging or a separate native reconstruction and report the trade-off.

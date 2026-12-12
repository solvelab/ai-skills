# The floor, with the defect behind each rule

"decision-hub" is the panel described in `SKILL.md`. A row with a WCAG number states that criterion
of [WCAG 2.2](https://www.w3.org/TR/WCAG22/). *(web)* and *(craft)* mark a row taken from the
guidelines of Vercel and from impeccable, both in `sources.md`. A row marked *judgement* has neither
a measurement nor a standard behind its exact value.

## Reading

| Rule | The defect it prevents |
|---|---|
| Text has contrast of at least 4.5:1; large text (24 px, or about 18.7 px bold) at least 3:1 (1.4.3) | decision-hub: menu titles in white at 45% opacity gave 4.17:1, and the white "ATIVA" (active) on green gave 3.65:1. Both looked fine to whoever wrote them |
| Field borders, focus rings and icons that carry meaning have at least 3:1 (1.4.11) | A pale field on a pale page is not recognised as a field. decision-hub, both versions: borders at 1.49:1 and 1.3:1 |
| Placeholder text meets 4.5:1 too (1.4.3), and is never the only label (3.3.2) | The label vanishes on the first keystroke, when the person needs it. decision-hub, both versions: hints at 3.41:1 and 2.63:1 |
| State is written, not only coloured (1.4.1) | Red and green rows are the same row for part of the readers |
| Paragraphs stay under about 75 characters per line (*judgement*) | On a wide screen the eye loses the start of the next line |

## Acting

| Rule | The defect it prevents |
|---|---|
| Everything clickable is a `<button>` or a link, reachable with Tab (2.1.1), with a visible focus (2.4.7) | A `<div>` with a click handler does not exist for a keyboard |
| Never remove the outline without putting another in its place *(web)* | The person tabs and cannot tell where they are |
| Targets are at least 24 × 24 px, or far enough apart that a 24 px circle centred on each touches no other (2.5.8) | Row actions in a table are missed on a phone. A lone digit as the link to a row passes by the spacing exception and is still hard to hit: link the name |
| Every field has a visible label tied to it (3.3.2); an icon-only button has an accessible name (4.1.2) | A screen reader announces "button", and nothing else |
| A destructive action names the object and can be undone, or asks first *(web, craft)* | "OK" on a deletion does not say what will be gone |
| Errors appear beside their field *(web)*, and the form keeps what was typed (*judgement*) | Retyping a long form because of one invalid date |

## States of a list or a form

| State | What it shows |
|---|---|
| Loading | That something is coming, in the place where it will appear. A result announced later uses `role="status"` (4.1.3) |
| Empty, first use | What will be here, and the button or link that creates the first one |
| Empty, filtered | That the filter hid everything, and how to clear it |
| Error | What failed, and how to try again, without taking down the rest of the page |
| In progress | What is running, how long it usually takes, and what stays unavailable meanwhile |
| Full | Long names, many rows, large numbers |

The defect behind the table *(craft)*: somebody will see every one of these screens, and the one nobody
drew shows up blank. In the rejected panel the list
stayed on screen with no rows while it loaded, when it was empty and when the request failed.

## Narrow screens

| Rule | The defect it prevents |
|---|---|
| At 390 px the page itself does not scroll sideways (1.4.10 asks for it down to 320 px) | Half of every line is off the screen |
| A wide table scrolls inside its own box, with the identifying column and the action visible first (*judgement*) | decision-hub, both versions: at 390 px the last columns are cut at the edge, and nothing says there is more |
| A menu that does not fit folds or wraps; a strip that scrolls sideways shows that it does (*judgement*) | decision-hub, approved version: "Exemplos para treino" (training examples) is cut in half and four entries are out of sight |

## Motion

| Rule | The defect it prevents |
|---|---|
| Only a change of state moves: opens, closes, saves, fails *(craft)* | Entrances on every section delay the person who came to work |
| Around 150 to 200 ms (*judgement*), naming the properties instead of `transition: all` *(web)* | A slow transition is paid on every click, all day |
| `prefers-reduced-motion: reduce` removes it, and nothing depends on having seen it *(web, craft)* | Movement makes some people ill |

## Measuring it in the page

Run in the browser's console, or through the automation tool's `evaluate`, on each screen at each
width. It passes with the `width` you asked for, `texts` above 0,
`overflow: 0`, `low: []` and `borders: []`.

```js
(() => {
  const ctx = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  const rgba = (css) => {
    ctx.clearRect(0, 0, 1, 1);
    ctx.fillStyle = css;
    ctx.fillRect(0, 0, 1, 1);
    return [...ctx.getImageData(0, 0, 1, 1).data];
  };
  const over = (top, under) => under.map((v, i) => top[i] * (top[3] / 255) + v * (1 - top[3] / 255));
  const ground = (el) => {
    const chain = [];
    for (let e = el; e; e = e.parentElement) chain.unshift(getComputedStyle(e).backgroundColor);
    return chain.reduce((back, css) => over(rgba(css), back), [255, 255, 255]);
  };
  const channel = (v) => (v / 255 <= 0.04045 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4);
  const light = ([r, g, b]) => 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b);
  const ratio = (css, back) => {
    const [a, b] = [light(over(rgba(css), back)), light(back)].sort((x, y) => y - x);
    return Number(((a + 0.05) / (b + 0.05)).toFixed(2));
  };
  const visible = (el) => el.getClientRects().length > 0 && getComputedStyle(el).visibility === "visible";
  const low = [], borders = [], clipped = [];
  let texts = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const text = walker.currentNode.textContent.trim();
    const el = walker.currentNode.parentElement;
    if (!text || !visible(el)) continue;
    texts += 1;
    const style = getComputedStyle(el);
    const px = parseFloat(style.fontSize);
    const large = px >= 24 || (px >= 18.66 && Number(style.fontWeight) >= 700);
    const value = ratio(style.color, ground(el));
    if (value < (large ? 3 : 4.5)) low.push([text.slice(0, 40), value]);
  }
  for (const el of document.querySelectorAll("input, select, textarea")) {
    if (!visible(el) || ["checkbox", "radio", "file", "range"].includes(el.type)) continue;
    const name = el.labels?.[0]?.textContent.trim().slice(0, 40) || el.ariaLabel || el.placeholder;
    const hint = el.placeholder ? ratio(getComputedStyle(el, "::placeholder").color, ground(el)) : 21;
    if (hint < 4.5) low.push([`placeholder: ${el.placeholder.slice(0, 40)}`, hint]);
    const value = ratio(getComputedStyle(el).color, ground(el));
    if (value < 4.5) low.push([`value of: ${name}`, value]);
    const edge = ratio(getComputedStyle(el).borderTopColor, ground(el.parentElement));
    if (edge < 3) borders.push([name, edge]);
  }
  for (const el of document.querySelectorAll("body *")) {
    if (visible(el) && getComputedStyle(el).overflowX !== "visible" && el.scrollWidth > el.clientWidth + 1)
      clipped.push([el.tagName.toLowerCase(), el.textContent.trim().slice(0, 30), el.scrollWidth - el.clientWidth]);
  }
  const { clientWidth: width, scrollWidth } = document.documentElement;
  return { width, texts, overflow: scrollWidth - width, low, borders, clipped };
})();
```

| Result | Meaning |
|---|---|
| `width` is not the one you set | The viewport was not applied, and nothing below describes that width. A visible scrollbar takes about 15 px |
| `texts: 0` | The page is blank or has not loaded: nothing was measured |
| `overflow` above 0 | Something is wider than the screen: find it and let it wrap or scroll inside its own box |
| an entry in `low` | That text, or that field's hint, fails the contrast row above. Text in a disabled control is exempt in WCAG; check that it really is disabled |
| an entry in `borders` | That field's edge is under 3:1. It is a defect unless the field is recognisable another way, such as a fill that contrasts with the page |
| an entry in `clipped` | That box hides this many pixels to the side. It is allowed when the person can see that there is more and the main action is not in the hidden part |

The width is the document's `clientWidth`, not `innerWidth`: under mobile emulation `innerWidth` grows
with the content, and a 600 px block on a 390 px screen measures as no overflow.

**False alarms**: text over a dark element that is a sibling, not an ancestor, is compared with the
wrong ground. Text inside a closed `<details>` is measured on purpose.

**What it does not see**: text over an image or a gradient, `opacity` set on an ancestor, text inside an
image, a canvas or a shadow root, focus rings, the contrast of icons, checkboxes and radio buttons, and
any state that is not on the screen at that moment. For those, pick the two colours in the browser's
inspector, and go through the screen with the Tab key.

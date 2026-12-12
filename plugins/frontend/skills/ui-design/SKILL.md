---
name: ui-design
description: >-
  Load BEFORE writing or changing anything a person will see in an app: a new or existing screen,
  page, panel, dashboard, form, table, dialog, settings or admin interface, in any framework, even
  when the request only names the feature ("build a settings page", "add a form", "cria uma tela",
  "adiciona um formulário"). Also when reviewing a UI, and when the user says "ugly screen", "make it
  look better", "the panel is confusing", "review this UI", "tela feia", "deixa mais bonito",
  "o painel ficou confuso", "não entendo essa tela", "melhora o visual". Makes a screen its owner
  understands unaided, with a deliberate look, an accessibility floor and proof by screenshot. Do NOT
  use for a landing page, campaign or portfolio (Anthropic's `frontend-design` covers them), for
  animating a drawing (`svg-animation`, `sprite-animation`, `r3f-animation`), for the API client
  behind the screen (`react-api-client`), or for FiveM NUI constraints (`fivem-nui-react`).
metadata:
  author: solvelab
  version: 1.0.1
  category: frontend
license: MIT
compatibility: >-
  Any environment with filesystem access. The proof step needs the interface running and a browser
  that can be driven or a person who can take screenshots.
---

# ui-design — the owner has to understand it

> **Verified against**: `Chrome for Testing 151.0.7922.34` · `playwright-core 1.66`. Probed on
> 2026-12-12: the measuring snippet in `references/floor.md` ran on the two versions of the panel
> described below (7 screens of the first, 8 of the second) at 1280 and 390 px, with simulated API
> data and without mobile emulation. The accessibility figures were read the same day in WCAG 2.2.
> The choices of type, colour and layout are judgement: no tool checks them, and the numbers given
> with them are starting points.

## The case that sets the bar

`solvelab/decision-hub`, October 2026 (a private repository: rejected at `4f9a07b`, approved at
`d2d49ed`; the quotes are in [issue 269](https://github.com/solvelab/ai-skills/issues/269)): an
admin panel that worked and passed its tests. Its owner, who does not program, opened it and
rejected it: "Ficou muito ruim. Eu não consigo entender nada..." (it turned out very bad, I can't
understand anything). After a redesign: "ficou muito mais explicativo e eu gostei" (far more
explanatory, and I liked it).

| | Rejected | Approved |
|---|---|---|
| Training form | `max_steps`, `learning_rate`, button "Enfileirar" (enqueue) | "Exemplos para treinar" (examples to train on), the two numbers folded under "Opções avançadas" (advanced options), button "Começar treino" (start training) |
| State in the header | "Kev fora" (Kev out) | "Modelo desligado" (model off), then why, then the command that turns it on |
| Job status | `running`, `succeeded`, `failed` | "Treinando", "Concluído", "Falhou" (training, done, failed) |
| Top of each screen | a title | what the screen is for and what to do on it |
| Type | 21 of the 23 texts on the test screen at 14 px | six sizes on the same screen, from 12 to 24 px |

Measured afterwards with the same simulated data, the approved panel fails more text than the
rejected one: its menu titles have 4.17:1 and its field hints 2.63:1, where text needs 4.5:1. So the
two proofs do not replace each other: measuring does not tell you whether a person understands the
screen, and a person who likes the screen does not tell you whether it is legible.

## 1. Read who uses it, before any pixel

Answer from the request, the repository or the owner, and write the answers in the plan:

- **Who**, and what they already know. Which words of this domain do they say themselves?
- **What they came to do**, how often, and what happens if they get it wrong.
- **Where**: device, width, light, one hand or a desk.

| The screen is for | Then |
|---|---|
| Getting work done (admin, dashboard, form, settings) | This skill. Standard controls in the usual places; the design shows in clarity |
| Convincing a visitor (landing, campaign, portfolio) | Not this skill: Anthropic's `frontend-design` |

`frontend-design` describes itself for any new or reshaped UI, so both may load for "redesign my admin
panel". On a screen for work this skill decides: no aesthetic risk with the layout, the navigation or
the controls.

A screen with two audiences serves the less technical one first, and keeps the technical detail one
click away.

## 2. Speak the language of who uses it

- Every screen opens with one or two sentences: what it is for, what to do now.
- A name from the code or the contract (`state`, `max_steps`, `passed`) is never a main label. It
  may appear inside a collapsed technical block.
- A technical term that has to stay gets a "?" beside it: a real button that opens the explanation.
- State is a sentence with three parts: what is happening, why, and the next step.
- The main action agrees with the state. A version that failed its test does not offer "Promote" as
  the strongest button on the screen: the state comes first, and the button is off with the reason.

Full rules, with before and after: [`references/copy.md`](references/copy.md).

## 3. Commit to a look

Decide these once for the product, as tokens, before building the first screen. They are judgement;
each says what goes wrong without it:

- **Type**: one family. Sizes come from a base and a ratio, `size = base × ratio^n`; base 14 px and
  ratio 1.2 give 14, 17, 20, 24. With one size for everything, as in the rejected panel, nothing
  says where to start. Self-host the font when the content security policy blocks others. Numbers in
  tables use `font-variant-numeric: tabular-nums`, so digits line up.
- **Colour**: one committed colour for the frame (menu or header), calm content on it, and one
  accent used only for the main action, the selection and links: an accent spread over everything
  points at nothing. Green, amber and red mean state and nothing else.
- **Hierarchy**: one main action per screen, because two strong buttons make the person guess. Space
  separates groups, and a heading sits closer to what it introduces than to what came before.
- **One signature**: a single element that belongs to this product, tied to what it does; without it
  the screen could be any product's, and with several they compete. In the panel above it is the
  status lamp. Everything around it stays quiet.
- **Icons**: one line-drawn set with one stroke width. Mixed sets read as pieces of different
  programs.

An existing product already made these choices. Read its tokens and components and extend them; a
new screen in a different style is a defect even when it is prettier.

Then compare the plan with [`references/refused-patterns.md`](references/refused-patterns.md), the
looks that show nobody chose.

## 4. Build on the floor

These are not traded for style. Details, reasons and how to measure:
[`references/floor.md`](references/floor.md).

| Floor | Passes when |
|---|---|
| Contrast | text ≥ 4.5:1; large text, field borders and icons that carry meaning ≥ 3:1 |
| Keyboard | every control is reached with Tab and shows where the focus is |
| States | every list and form has loading, empty and error, each saying what to do |
| Narrow screen | at 390 px the page does not scroll sideways and the main action is visible |
| Motion | only on a change of state, short, and off under `prefers-reduced-motion` |
| Meaning | never by colour alone: the word is there too |

## 5. Prove it before saying it is done

1. Run the real application with realistic data: long names, an empty list, a slow answer, a failure,
   and each state that changes a colour. A simulated API is fine, and answering the requests in the
   browser automation (Playwright's `page.route`) reaches the states a healthy server hides; say so.
2. Capture **every** screen at desktop width (1280 px) and at 390 px, its loading, empty and error
   states included. Set the width through the automation tool's viewport or the browser's device
   toolbar. Chrome's `--window-size=390,844` is the wrong way: it laid the page out at 500 px.
3. **Open and look at each image.** A measurement of a blank page reports zero defects: during the
   probe above, a broken server gave 30 perfect results over 30 white screens.
4. Measure the floor with the snippet in `references/floor.md`. It passes with the `width` you asked for,
   `texts` above 0, `overflow: 0`, and `low` and `borders` empty on every screen; each remaining entry,
   and each one in `clipped`, is fixed or explained. It covers contrast and width only: go through each
   screen with the Tab key, and once with reduced motion on.
5. Read each screen as the person from step 1, and answer from the image alone: what is this for,
   what is the state now, what do I do next? An answer that needs the code is a defect.
6. When the item asks for the owner's approval, send the captures and wait for it. Their confusion
   is a finding, not an opinion to argue with.

Report what was captured, at which widths, with real or simulated data, and what was not checked.
With no way to run or capture the interface, say that the visual result is unverified; never call it
done from the code alone.

## Reviewing a screen that exists

Nothing is built, so the order changes:

1. Decide who uses it (step 1). If the owner cannot be asked, state the assumption at the top of the
   review.
2. Capture and measure (step 5, items 1 to 5), then go through steps 2 to 4 against the captures.
3. Write one finding per defect, not per screen: a defect that repeats is one finding that lists where.
   Each has the element, what the person experiences, and the replacement text or value.
4. Order them by what stops the person: cannot understand, cannot act, cannot read, looks careless.
   Open with the few that change the most.
5. For the look, propose the choices of step 3 in a few lines with values. A full redesign is another
   request.
6. Close with what already works, what was not checked, and the questions only the owner can answer.

Sources and their licences: [`references/sources.md`](references/sources.md).

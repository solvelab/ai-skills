# Looks that show nobody chose

This list is judgement, not measurement: these are what tends to appear when the decision was skipped.
If the owner asks for one, or the product's identity already uses it, it is a choice and it stays.
Otherwise, replace it. The last column says where the row comes from: the panel of `SKILL.md`
(*panel*), or a source in `sources.md` (*impeccable*, *frontend-design*).

| Refused | What goes wrong | Instead | From |
|---|---|---|---|
| A small label in capitals above a title | Two headings for one thing, and the first one says nothing | The title alone; a sentence below it if something is missing | impeccable, frontend-design |
| State words in capitals ("ATIVA", active) | It shouts, and competes with the main action. In the panel of `SKILL.md` it was also the only text, hints aside, that failed contrast | "Em uso" (in use), in normal case, in a quiet badge | panel |
| Gradient text | Part of the word loses contrast, and the emphasis has no meaning | Weight or size | impeccable |
| A coloured bar on the left edge of a notice | It marks every notice the same way, so it ranks none | A full border and a soft ground in the colour of the state, with the word | impeccable |
| A grid of identical cards with the same shadow | Everything weighs the same, so the eye has nowhere to start | A list or a table for items of one kind; different sizes for different importance | impeccable, frontend-design |
| A card inside a card | Two borders for one group | Space, or a thin line | impeccable |
| A giant figure and its caption at the top, by habit | It takes the best place without helping a decision | What the person came to check, with its comparison or its next step | impeccable, frontend-design |
| A modal where a block on the page would do | It hides what the person needs to read in order to answer | A section that opens in place. A modal is for an interruption that has to happen | impeccable |
| 01, 02, 03 on things with no order | It promises a sequence that does not exist | No number. Steps that do happen in order keep theirs | impeccable, frontend-design |
| Emoji or text characters as icons | They change from system to system, and ignore the colour and weight of the text | One icon set | impeccable |
| A monospaced font to look technical | It dresses ordinary text as code, and says nothing about it | Only code, commands and identifiers | impeccable, frontend-design |
| Near-black with one neon accent, or cream with a serif and terracotta | It is a combination generated pages fall into, whatever the subject | Colours taken from the product: what it is about, where it is used | frontend-design |
| Grey on white everywhere, with nothing committed | It reads as unfinished. It is the look of the rejected panel | The frame's colour and one accent, from step 3 of `SKILL.md` | panel, impeccable |
| Blur, glass and glow as decoration | Contrast comes to depend on what passes behind | A solid surface | impeccable |

**How to use the list**: look at the captures, not at the code. For each match, name the screen and
decide: replace it, or write down why it is a choice here. Two or more matches on one screen suggest
that step 3 was skipped: when building, go back to it instead of fixing them one at a time; when
reviewing, report it as one finding.

This skill ships no detector for these. impeccable has one, an engine with rules whose names match
several rows; it was not evaluated here, because this skill carries no scripts. Most rows also depend
on what is around the element (an ordered list may carry numbers, a product may own its capitals), so
the list is applied by looking at the capture.

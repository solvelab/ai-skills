# Can a person read it

One question, apart from the score: could a developer who knows the language, and not this project, find the right place in the
code a change leaves behind, and change it without help? The answer is `READABLE: yes`, `READABLE: no` or `READABLE: none`. What
each one does to the change is in [`SKILL.md`](../SKILL.md), *Can a person read it*.

## Contents

- [What decides](#what-decides)
- [The obstacles](#the-obstacles): `misleading-name`, `empty-name`, `mixed-jobs`, `hidden-trick`, `scattered-path`, `wrong-place`,
  `noisy-comment`
- [What is never an obstacle](#what-is-never-an-obstacle)
- [The method](#the-method)
- [Who compares the explanation with the request](#who-compares-the-explanation-with-the-request)
- [The second reading](#the-second-reading)
- [What the caller sends](#what-the-caller-sends)

## What decides

An obstacle is **blocking** only when you can name a simple change that a person would make in the wrong place, would make wrong,
or would not find where to make. A simple change is one somebody would really ask for in a sentence: another limit, another text,
one more field, one case less.

- **One** blocking obstacle, proven, is enough for `no`. **None** means `yes`, and that is as normal an answer as `no`.
- Every other obstacle only **slows** the reader. It is listed apart and never changes the answer, however many there are.
- **Judge from the place where the person makes the change**, with only what they see there. Whoever uses a piece sees its name, its
  parameters and its type, and has no reason to open its body. Whoever changes a line sees the lines around it, and not what depends
  on it further down or in another file.
- If the truth is plain in that place, the obstacle only slows. A line that shows the fact without making it clear, such as an
  operation on bits, tells them nothing.
- If a search for the words of the request leads to the right place, they find it: whatever made the way long only slows.
- Your own understanding proves nothing. You opened everything, and the person will open one or two places.

**Proof** is the file and the line, what a reader would think there, what the code really does, the simple change that would go
wrong, and what to do instead. An obstacle without file and line is not listed.

`none` is only for when what matters could not be read, with the reason. It is not a pass. A part that could not be read, when the
rest answers the question, is said beside a `yes` or a `no`. A change that leaves no code to read, such as one with only documents or only
deleted files, has no answer at all: do not ask for this reading, and say why there was none.

## The obstacles

The list is closed: what fits none of the seven is not listed. When one place fits two, choose the one whose correction solves it,
and list it once.

### `misleading-name`

The name of a function, parameter, type or file says one thing, and the code does another, or also does something that matters to
whoever uses it.

```python
def get_cart(user_id):
    cart = carts.find(user_id)
    cart.expires_at = now() + timedelta(days=7)
    carts.save(cart)
    return cart
```

- **A reader would get wrong**: they think it only reads. Asked for a report of open carts, they call it, and the report renews every cart.
- **Do instead**: call it `renew_cart`, or leave the renewal to the one place that wants it.
- **Not one**: a name that leaves out a detail nobody who uses it needs, such as the cache it reads from. No name says everything.

### `empty-name`

The name fits almost anything, so it does not lead to the code, and says nothing to whoever finds it in use.

```typescript
export function process(data: Product[], flag: boolean): Product[] {
  return data.filter((item) => (flag ? item.stock > 0 : item.stock === 0));
}
```

- **A reader would get wrong**: asked to show sold-out products too, they find `process(products, true)` in the page and change it
  to `false`. Now the page shows only the sold-out ones.
- **Do instead**: `filterByStock(products, inStock)`.
- **Not one**: `i` in a short loop, `data` where the library itself uses that word, a short name that lives and dies in a few lines.

### `mixed-jobs`

One piece does several jobs, woven together, so that a change to one of them also changes another.

```python
def close_order(order):
    items = [item for item in order.items if not item.cancelled]
    order.total = sum(item.price * item.quantity for item in items)

    order.closed_at = now()
    orders.save(order)
    mailer.send_receipt(order.customer, order.total)

    for item in items:
        stock.remove(item.sku, item.quantity)
```

- **A reader would get wrong**: asked to leave gifts out of the total, they add `and not item.gift` to the list right above it. The
  same list feeds the stock further down, and the gifts stop leaving it.
- **Do instead**: move the stock to a function of its own, called with the order, or build each list where it is used.
- **Not one**: a long function that does one job from top to bottom, or one that calls its steps in order, each with a clear name.
  Length alone is never an obstacle.

### `hidden-trick`

The code works for a reason that cannot be seen in it: an operator used for its side effect, a number whose meaning nobody wrote,
lines that only work in that order.

```typescript
export function nextSlot(slot: number): number {
  return (slot + 1) & 7;
}
```

- **A reader would get wrong**: asked to go from 8 slots to 10, they change 7 to 9, and from then on only slots 0 and 1 are used.
- **Do instead**: `(slot + 1) % SLOT_COUNT`. When the trick has to stay, one comment with the reason.
- **Not one**: what is normal in the language or the framework, such as a comprehension, `?.`, a decorator or a hook, even when it
  is new to somebody. Neither is a trick with its reason beside it, when the reason is true.

### `scattered-path`

To follow or change one thing, a person goes through places that decide nothing, or the trail stops before the place that decides.

```python
# orders/api.py
def create_order(request):
    return service.create(request)

# orders/service.py
def create(request):
    return manager.handle("create", request)

# orders/manager.py
def handle(action, request):
    return handlers[action](request)
```

- **A reader would get wrong**: asked to change the minimum order, they open three files that only pass it on. The last one picks
  the function by a text, and nothing there says where that function is. They do not find where to make the change.
- **Do instead**: call the function that decides, and delete what only passes it on.
- **Not one**: the steps the framework asks for, or a helper one jump away whose name says what it does. Count what the person could not
  predict, not the files.

### `wrong-place`

The piece is in a file or folder where nobody who needs it would look.

```typescript
// src/utils/dates.ts
export function freight(total: number): number {
  return total > 150 ? 0 : 20;
}

export function daysBetween(start: Date, end: Date): number {
  return (end.getTime() - start.getTime()) / 86_400_000;
}
```

- **A reader would get wrong**: asked to change the value for free shipping, they look in the shipping folder and search for
  `shipping`. Neither leads here, so they write a second rule.
- **Do instead**: move `freight` to the shipping folder.
- **Not one**: the place where the project keeps everything of that kind, even if you would organise it in another way.

### `noisy-comment`

A comment that contradicts the code, repeats it, or hides it in the middle of text or of old code commented out.

```python
# Days until an unpaid order is cancelled.
PAYMENT_LIMIT = 48


def is_overdue(order):
    # Return whether it is overdue.
    return hours_since(order.created_at) > PAYMENT_LIMIT
```

- **A reader would get wrong**: asked to give people a week, they trust the first comment and write 7. Orders are now cancelled
  after seven hours. The second comment only repeats the line, so it only slows.
- **Do instead**: call it `PAYMENT_LIMIT_HOURS`, and delete both comments.
- **Not one**: a comment that says why, or states a limit, and is true. Neither is one that a tool of the project requires.

## What is never an obstacle

- **Taste.** If you would only have written it in another way, leave it out.
- **A number**: of lines, of levels, of parameters, of files. There is no limit here. Say what would go wrong, or do not list it.
- **What is normal** in the language or in the framework.
- **The language a name is written in.** That is `code-locale`.
- **A defect.** The explanation says what the code does, defect included. Looking for defects is the job of the checks of this
  skill and of `bug-hunter`.

**What to do instead** never asks for more layers, files or comments when a better name or a better place solves it. Say what to
do, without writing the code.

## The method

A model understands code that a person does not, so it predicts first and reads after. Where the prediction fails, the name or the
place may be misleading.

1. **Names only.** Look at the folders, the file names and the lines that define functions, parameters and types. No body, no
   comment, no old version. Write a numbered prediction for each file and each definition the change created or touched: what it
   should do. Then write one or two simple changes, and where you would make each. The first message ends here, and the code stays
   closed until the caller releases it.
2. **The code.** Open it and compare. Make each simple change in your head, and follow what it makes you open, keeping the list of
   files in order.
3. **The old version**, last, and only to tell what the change caused from what was there. The explanation is about the code as it is
   now.

- A prediction is **wrong** when the code does something else that matters to whoever uses or changes it. One that is only
  incomplete is not.
- A wrong prediction is a sign, not an obstacle. It becomes one when the name or the place is to blame, and not your guess.
- Everything comes from the code. An explanation that comes from outside it, from anybody, does not make a name clear: the next
  reader will not have it. A comment is part of the code, and a claim to check.

**What was there before.** What was already hard to read goes in a list of its own and does not change the answer. It counts as
part of the change when the change made it worse or made it false, such as an old function that got a second job and kept its
name.

## Who compares the explanation with the request

The answer carries an explanation of what the changed code does, in plain words: what happens, when, to whom, and with which
limits. Somebody who never opens the code can check it.

The reader does not know the request and never makes this comparison. Whoever has the request makes it: the person, or the one who
questions the result, such as the `devils-advocate` agent, when the caller sends the explanation with the delivery. If nobody made it, the
caller says so.

When the two differ, either the code does something else or it misleads whoever reads it. Both are problems of the change, and it
does not pass until that is settled, even with `READABLE: yes`.

## The second reading

With the author's answers and the corrected tree, judge again only the numbers that were corrected or disputed: `fixed`,
`withdrawn`, `slows` or `stays`. Add no new obstacle, except one that the correction created. An author's explanation does not settle an
obstacle while the code still says something else. The numbers that nobody answered stay as they were, still count, and are listed again, so that
none is lost in a later reading. When the correction changed what the code does, the explanation is written again, and compared again.

## What the caller sends

Two messages to the same agent, so that it stops before the code. Asking for both in one message did not work: the agent opened the code
first in three trial readings out of three. Nothing blocks its tools in the first message, so its word that no code is open is only
its word. The record of its commands is the proof.

1. **The first**: the work tree, the changed files with their lines, and the base. Nothing else: no request, no explanation, no score.
   It answers with `PREDICTIONS` and stops.
2. **The second**, only after the predictions arrived: `The code is released.` Nothing else. It answers with `READABLE`. A release
   sent before the predictions does not count: send it again.

| Caller | First message | Second message |
|---|---|---|
| a session that dispatches the agent | `Agent`, and keep the id it gives back | `SendMessage` to that id |
| a command line | `claude -p --agent ai-skills-workflow:code-readability-reviewer --output-format json "<first>"`, and keep `session_id` | the same command with `--resume <session_id> "The code is released."` |

- `READABLE: yes` or `no` in the answer to the first message is not a reading, because it has no predictions. `READABLE: none` there means that the method or the base
  did not open, and `MISSING` that something was not sent: correct that and send the first message again, without the release.
- A new agent does not replace the second message, because it has no predictions. If the caller cannot continue the same one, nobody
  read the change, and it says so.
- The second reading takes one message, with what [it asks for](#the-second-reading).

What goes in the first message, from the root of the work tree:

```bash
base=$(git merge-base origin/main HEAD)   # the branch the change goes to
cd "$(git rev-parse --show-toplevel)"
# each changed file with its lines; where lines were only deleted, the line of that place
git diff --name-only -z --diff-filter=d "$base" | while IFS= read -r -d '' file; do
  printf -- '- %s: ' "$file"
  git diff -U0 --no-color --no-ext-diff "$base" -- "$file" | awk '/^@@ / {
    split(substr($3, 2), r, ","); n = (r[2] == "") ? 1 : r[2]; first = (r[1] < 1) ? 1 : r[1]
    printf "%s%d-%d", sep, first, (n > 0 ? first + n - 1 : first); sep = ", " } END { print "" }'
done | grep -v ': $'                     # a file where only the permission changed has no lines
git ls-files -z --others --exclude-standard | tr '\0' '\n'   # new files not added yet: send them as "whole"
git diff --name-status --diff-filter=RD "$base"              # moved (send the old path too) and deleted
```

- Send `$base`, the commit, and not the name of the branch, which may have gone on since.
- Leave out documents and generated files.
- Do not send the diff. It shows the old version and the new one before the reader has predicted anything.

The model and the effort are in [`SKILL.md`](../SKILL.md), *Who applies it*.

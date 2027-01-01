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
- If what the person has to open for that change already tells them the truth before they finish it, the obstacle only slows. A line that
  shows the fact without making it clear, such as an operation on bits, tells them nothing.
- Your own understanding proves nothing. You opened everything, and the person will open one or two places.

**Proof** is the file and the line, what a reader would think there, what the code really does, the simple change that would go
wrong, and what to do instead. An obstacle without file and line is not listed.

`none` is only for when what matters could not be read, or the change has no code: only documents, data or generated files. Say
which. A part that could not be read, when the rest answers the question, is said beside a `yes` or a `no`.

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
    total = 0
    for item in order.items:
        total += item.price * item.quantity
        stock.remove(item.sku, item.quantity)
    order.total = total
    return order
```

- **A reader would get wrong**: asked to leave gifts out of the total, they skip them at the top of the loop, and the gifts stop
  leaving the stock.
- **Do instead**: add up the total first, and take the items out of the stock after it. Two steps in the same function are enough.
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
- **Not one**: the place where the project keeps everything of that kind, even if you would organise it in another way. If a
  search for the words of the request finds it, it only slows.

### `noisy-comment`

A comment that contradicts the code, repeats it, or hides it in the middle of text or of old code commented out.

```python
# The price is in dollars.
def charge(customer, price):
    # Call the gateway.
    gateway.charge(customer.id, cents=price)
```

- **A reader would get wrong**: asked to charge a fee of 5 dollars, they trust the first comment and call `charge(customer, 5)`,
  which charges 5 cents. The second comment only repeats the line, so it only slows.
- **Do instead**: call the parameter `price_in_cents`, and delete both comments.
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
   should do. Then write one or two simple changes, and where you would make each. All of this is written before any code is
   opened.
2. **The code.** Open it and compare. Make each simple change in your head, and follow what it makes you open, keeping the list of
   files in order. Write the explanation.
3. **The old version**, only now, and only to tell what the change caused from what was there.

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

The reader does not know the request and never makes this comparison. Whoever has the request makes it: the person or, in the
rite, whoever questions the result (the `devils-advocate` agent, which receives the explanation with the delivery).

When the two differ, either the code does something else or it misleads whoever reads it. Both are problems of the change, and it
does not pass until that is settled, even with `READABLE: yes`.

## The second reading

With the author's answers and the corrected tree, judge again only the numbers that were corrected or disputed: `fixed`,
`withdrawn` or `stays`. Add no new obstacle, except one that the correction created. An author's explanation does not settle an
obstacle while the code still says something else.

## What the caller sends

The work tree, the changed files with their lines, and the base. Nothing else: no request, no explanation, no score. From the root
of the work tree:

```bash
base=$(git merge-base origin/main HEAD)   # the branch the change goes to
# the changed lines, as path:first-last
git -c core.quotePath=false diff -U0 --no-color --no-ext-diff --src-prefix=a/ --dst-prefix=b/ --diff-filter=d "$base" |
  awk '/^\+\+\+ b\// { file = substr($0, 7); sub(/\t$/, "", file) }
       /^@@ / { split(substr($3, 2), r, ","); n = (r[2] == "") ? 1 : r[2]; print file ":" r[1] "-" (n > 0 ? r[1] + n - 1 : r[1]) }'
git -c core.quotePath=false ls-files --others --exclude-standard              # new files not added yet: send them whole
git -c core.quotePath=false diff --name-status --diff-filter=R "$base"        # files that moved: send the old path too
```

- Send `$base`, the commit, and not the name of the branch, which may have gone on since.
- Leave out documents and generated files.
- Do not send the diff. It shows the old version and the new one before the reader has predicted anything.

The model and the effort are in [`SKILL.md`](../SKILL.md), *Who applies it*.

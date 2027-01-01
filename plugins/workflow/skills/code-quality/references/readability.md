# What makes code hard to read

A closed list for whoever writes code, and for a person who reviews it. The question behind it: could a developer who knows the language, and not this project, find
the right place and change it without help?

It gives no verdict. An agent that said yes or no from this list failed its two trials, where no person took part: see [`SKILL.md`](../SKILL.md), *Can a person read it*.

## Contents

- [What decides](#what-decides)
- [The obstacles](#the-obstacles): `misleading-name`, `empty-name`, `mixed-jobs`, `hidden-trick`, `scattered-path`, `wrong-place`,
  `noisy-comment`
- [What is never an obstacle](#what-is-never-an-obstacle)

## What decides

Think of a simple change that somebody would really ask for in a sentence: another limit, another text, one more field, one case less. An obstacle is worth
correcting first when a person would make that change in the wrong place, would make it wrong, or would not find where to make it. Every other obstacle only slows
the reader down.

- **Judge from the place where the person makes the change**, with only what they see there. Whoever uses a piece sees its name, its
  parameters and its type, and has no reason to open its body. Whoever changes a line sees the lines around it, and not what depends
  on it further down or in another file.
- If the truth is plain in that place, the obstacle only slows. A line that shows the fact without making it clear, such as an
  operation on bits, tells them nothing.
- If a search for the words of the request leads to the right place, they find it: whatever made the way long only slows.
- Whoever wrote the code, or read all of it, is the worst judge: they know what it does, and the next person will open one or two places.

To point an obstacle out to somebody, give the file and the line, what a reader would think there, what the code really does, the
simple change that would go wrong, and what to do instead. What was already there before a change is not a problem of the change, except when the change made it worse or made it false, such as an
old function that got a second job and kept its name.

## The obstacles

The list is closed: what fits none of the seven is not an obstacle. When one place fits two, choose the one whose correction solves it,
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
- **Do instead**: two functions, `onlyInStock(products)` and `onlySoldOut(products)`. The call then says what it keeps, and showing everything
  means deleting the call.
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

- **A reader would get wrong**: asked to go from 8 slots to 10, they change 7 to 9. Starting from slot 0, only slots 0 and 1 are ever used.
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
  the function by a text, and nothing there says where that function is. A search for `minimum` finds nothing either, because the rule
  calls it `floor`. They do not find where to make the change.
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

- **Taste**, such as only preferring to write it in another way.
- **A number**: of lines, of levels, of parameters, of files. There is no limit here: what counts is what would go wrong.
- **What is normal** in the language or in the framework.
- **The language a name is written in.** That is `code-locale`.
- **A defect.** Looking for defects is the job of the checks of this skill and of `bug-hunter`.

**What to do instead** never asks for more layers, files or comments when a better name or a better place solves it. Say what to
do, without writing the code.

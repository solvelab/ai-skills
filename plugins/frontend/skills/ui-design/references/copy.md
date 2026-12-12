# The words on the screen

The examples are from the panel in `SKILL.md`, in the language of its users, with a translation. One
marked *(illustrative)* was written for this page. The rules come from that panel, and from the
sources named beside them in `sources.md`.

## Labels

| Rule | Instead of | Write |
|---|---|---|
| Name things as the person does | `state (texto ou objeto JSON)` (text or JSON object) | "Texto que o modelo vai ler" (text the model will read) |
| Name a choice by what it gives | `noul`, `choice`, `score` | "Sim ou não", "Escolher uma opção", "Nota numa escala" (yes or no, pick an option, a grade) |
| Do not ask for what the program can make | a field for the question's id | nothing: the id is generated |
| Fold what has a good default | `max_steps` and `learning_rate` in the main form | "Opções avançadas" (advanced options), with the default explained |
| Put the unit and the meaning in a column title | `p95` | "5% mais lentas" (slowest 5%), with a "?" that says what it hides and shows |

The defect: each raw name forced the owner to ask somebody who had read the code.

How to find them: list every visible string, and search for each one in the API schema, the enums
and the column names. A string that matches is a raw name until somebody shows that the users say
it. The search misses the words of the trade, which are in no schema: the parts of the system
("gateway", "worker") and the statistics ("p < 0.05", "MAE"). For each noun left, ask whether the
person from step 1 would say it.

## The opening of a screen

One or two sentences under the title: what this screen is for, and what to do on it. They add to the
title; "Aqui você vê os treinos" (here you see the trainings) under "Treinos" adds nothing.

> **Treinar.** Treinar é o modelo estudar um conjunto de exemplos e virar uma versão nova, que sabe
> mais do seu caso. Quando o treino termina, a versão nova faz sozinha a prova de qualidade, e você
> decide em Versões se a coloca em uso.

(Training is the model studying a set of examples and becoming a new version, which knows more about
your case. When it ends, the new version takes the quality test by itself, and you decide under
Versions whether to use it.)

## State

| Part | Example |
|---|---|
| What is happening | "Modelo desligado" (model off) |
| Why | "Ele precisa da placa de vídeo, que deve estar ocupada por outros programas" (it needs the graphics card, which other programs are probably using) |
| What to do | "Para ligar, feche esses programas e rode:" and the command, ready to copy |

When the program does not know the cause, it says so ("deve estar": probably), and does not invent
one.

## Actions

- A verb and its object: "Começar treino" (start training), "Criar chave" (create key). "OK", "Enviar"
  (send) and "Enfileirar" (enqueue) leave the person guessing what will happen.
- One action keeps one name in the menu, the title, the button, the message and the documentation.
  A button "Colocar em uso" (put in use) ends in "Em uso" (in use). With "Promovida" (promoted) the
  person looks for a second thing that does not exist.
- Before something slow or hard to undo, say beside the button what will happen and for how long. In
  the panel, training takes the model offline for about an hour.
- A disabled button has the reason next to it; without it, the screen looks broken.

## Errors

What happened, then how to get out, in that order. The technical message goes in a collapsed block,
for whoever is going to fix it. No blame, no jokes, and no cause the program did not confirm.

| Instead of | Write |
|---|---|
| "CUDA out of memory" | "O treino parou: faltou memória na placa de vídeo. Feche os programas que a usam e comece outro." *(illustrative)* (training stopped, the graphics card ran out of memory; close the programs using it and start another) |

## Form

- Sentence case everywhere, in titles and buttons too: capitals on every word hide which ones are names.
- Short sentences, one idea each. If the heading already said it, the text below says something else;
  a repeated text teaches the person to skip the next one.
- Dates, numbers and money in the reader's format, through the platform (`Intl` in a browser), not
  assembled by hand: 03/04 is two different days.
- The text a browser draws by itself, such as the file button and the date format, follows the
  browser's language. In an automated capture it may appear in English: confirm before reporting it.
- The interface has one language. The strings follow the user's; the identifiers behind them stay
  English (`code-locale` skill).
- A whole sentence per message, with its variables inside it. Fragments joined in code cannot be
  translated.

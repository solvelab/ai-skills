#!/usr/bin/env python3
"""check-identifier-locale — flag non-English identifiers in the machine layer.

Doctrine: the `code-locale` skill. Prose (comments, docstrings, commit and issue text, docs,
user-facing strings) follows the repository's working language. Anything a machine parses —
identifiers, file and module names, REST path segments, DB tables and columns, enum values, event
and topic names, config keys, log field keys — is English and ASCII. This script checks the second
half only.

Stdlib-only, Python 3.9+. Copy it into a target repository and wire it into pre-commit and CI.

    check-identifier-locale.py FILE [FILE...]     scan files
    git diff | check-identifier-locale.py --diff -   scan ADDED lines of a unified diff
    check-identifier-locale.py --markdown-fences DIR  scan language-tagged fences in .md files
    check-identifier-locale.py --stdin --lang python  scan stdin as one file
    check-identifier-locale.py --selftest            prove every tier still fires
    check-identifier-locale.py --gate-unknown FILE   make en-unknown findings fail the run
    check-identifier-locale.py --en-dict LIST FILE   answer "is this English?" from another list

WHY --diff IS THE DEFAULT ADOPTION MODE
    Whole-tree enforcement turns a legacy repository red on day one, and a check that blocks every
    pipeline is bypassed within a week. `--diff` reads only added lines, which is the mechanical
    form of the "new code is English; existing names migrate by tier" policy in
    `references/migration.md`.

KNOWN LIMIT — what this check does NOT catch. A passing run is not proof of full compliance.
    1. Portuguese words that are also English words are deliberately absent from the lexicon
       (`data`, `total`, `real`, `local`, `custom`, `nota`, `valor`, `sensor`, `motor`, `area`,
       `agenda`, `media`, `mesa`, `favor`). `dataUsuario` is caught through `usuario`; a bare
       `data` is not, and never will be.
    2. The Portuguese lexicon is a word list, not a language model, so any Portuguese noun outside
       it passes the GATING tiers. Since 2026-08-26 the closed-world question catches most of what
       escapes there — `prazos/` and `chaveAcesso` are reported as `en-unknown` — but as an ADVISORY
       finding that does not fail the run. Gating on it is `--gate-unknown`, opt-in.
    3. Suffixes -mento, -dor and -vel are NOT rules, because of `memento`, `vendor` and `level`.
       A CI blocker on `vendorId` would end the rule, so those families escape by design.
    4. Segments under MIN_SEGMENT characters are skipped, so abbreviations escape: `qtd`, `usr`,
       `pgto`, `end`.
    5. Spanish, Italian and French are out of scope.
    6. Identifiers built at runtime escape: dynamic SQL, template strings, getattr, Lua table keys
       assembled from variables.
    7. Comments, docstrings and non-path string literals are stripped before analysis, including
       multi-line blocks (Python triple quotes, `/* */`, `--[[ ]]`) whose interior lines carry no
       delimiter. They are the prose layer, and scanning them would fire on every correct
       Portuguese comment. In --diff mode this takes the file itself, read from the working tree, to
       know whether an added line sits inside a block opened above the hunk. When the tree does not
       hold the version the diff describes (a staged file edited again, a diff read outside its
       checkout) only the added lines are read, and the answer can be wrong both ways: prose added in
       the middle of a block is reported as code, and code added after a block that an unchanged line
       closes is taken as prose. The file is looked for at the repository root first, then in the
       working directory and above it. When two of them hold the added lines at the same numbers, the id
       in the diff's `index` line decides, and without a match the first one is read. So the answer can be
       another file's when that id matches none of them (edited after `git add`, a content filter other
       than line endings, a file that cannot be read, a diff with no `index` line) and the first one
       that holds the lines is not the file changed. A line cut at a form feed or a lone carriage
       return whose rest is exactly git's note for a missing final line break is taken for the note,
       and the lines after it are numbered one too low.
       The stripped fragments are not lost: `split_prose()` hands them, with their kind, to the
       prose detector beside this file (`check-prose-locale.py`), which measures the other half of
       the rule where a repository declares its prose language.
    8. In --markdown-fences mode, untagged fences are skipped. This is load-bearing, not an
       oversight: a fence of Portuguese commit-message examples is prose and must not be flagged.
    9. Branch names, PR titles and issue text are not files and are never scanned. They are
       convention-only.
    10. Only the languages in COMMENT_SYNTAX are tokenized for CONTENT. Files with any other
       extension have their path measured and their content reported as skipped, never as passing.
    11. The path tier measures the path relative to the working directory, or the file's own name
       when the file lies outside it. A Portuguese directory ABOVE the project — a home directory, a
       mount point, a machine name — is never reported, because it is not the project's machine layer.
    12. In --diff mode the path is measured only for files the diff ADDS, decided by the
       `--- /dev/null` header the diff itself writes. A file that already exists is never reported on
       its name: renaming it is the migration policy's decision (references/migration.md), not this
       check's. A rename appears as an add, so the new name is measured and the old one is not.
       A `+++` path in a vendored or generated tree (VENDOR_PARTS, `.min.`) is skipped whole in
       --diff mode — path and added lines — and reported as skipped, the same exclusion file mode
       applies. That decision is by PATH only: a diff carries no file body, so `is_minified` never
       runs in this mode, and a generated file outside those trees is measured as written code.
    13. A file name has nowhere to carry an inline `locale-ok:` comment, so ALLOWLIST_FILE is its only
       waiver — the path or one of its segments, one per line.
    14. An inline waiver covers ITS OWN line and the next one, nothing further. A waiver written at
       the top of a multi-line construct does not reach the offending line three lines down, and the
       finding stands. Measured while writing this tier: the same mistake was made twice, once in
       this docstring and once in a test fixture.
    15. The English list is imported and deliberately permissive, so it carries words that are not
       English at all — measured 2026-08-26, 11 of 28 common Portuguese words were in it. That is
       what `not-english.txt` subtracts, one audited line at a time. A Portuguese word still in the
       list passes the closed-world question silently, and the fix is one line in that file.
    16. A word that is genuinely English AND Portuguese (`data`, `local`, `total`, `valor`, `dados`)
       passes BOTH questions and always will. Neither a lexicon nor a dictionary can separate them
       without reading the surrounding meaning.
    17. `en-unknown` is advisory by default: it never changes the exit code unless --gate-unknown is
       passed. A run that prints advisory findings and exits 0 is behaving as designed.
    18. Rust: a nested block comment (`/* /* */ */`) ends at the first `*/`; a plain string that runs over
       several lines, and a raw string with three or more `#`, can leak their content as code; a char
       literal holding a double quote (`'"'`) hides the rest of its line.

THE TWO QUESTIONS
    `pt-verb`, `pt-noun`, `pt-morphology` ask "is this word Portuguese?" — open world, high
    confidence, and they GATE. `en-unknown` asks "is this word English?" — closed world, lower
    confidence, and it is ADVISORY: it prints and counts separately, and only fails the run under
    --gate-unknown. Inverting the question is what stops an unknown word from being treated as
    approved; keeping it advisory is what stops a legacy tree from turning red on day one, which is
    the same reason --diff exists.

Exit code: 1 if any gating finding, else 0. With --gate-unknown, advisory findings count too.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

MIN_SEGMENT = 4
ALLOWLIST_FILE = ".identifier-locale-allow"
WAIVER_RE = re.compile(r"locale-ok\s*:\s*(\S.*)$")
# What git writes in a diff after the last line of a file with no line break at its end. Not a line of the file.
NO_NEWLINE_NOTE = "\\ No newline at end of file"

# ── The second question: is this word English? ────────────────────────────
# The lexicon below answers "is this word Portuguese?", and its own KNOWN LIMIT 2 says what that
# costs: the open vocabulary is the whole language, so an unknown word is treated as approved. The
# closed-world question inverts the failure: what the check does not recognise is surfaced.
#
# The lists ship beside this file rather than being read from the host, so the same segment produces
# the same verdict on a laptop, in CI and inside a write-time hook. Provenance, licence and the
# measurement that rejected the host dictionary: english-words.SOURCE.md.
ENGLISH_WORDS_FILE = "english-words.txt.gz"
PROGRAMMING_WORDS_FILE = "programming-words.txt"
NOT_ENGLISH_FILE = "not-english.txt"
_english_cache: "set | None" = None

# ── Portuguese signals ────────────────────────────────────────────────────
# Tier 2: morphology, matched against a whole segment.
# A bare `oes$` was tried and removed: it fires on the English `Does`, found in `DoesNotContain`
# in skills/assettoserver-plugin/SKILL.md:263 and skills/bug-hunter/references/track-dotnet-plugin.md:19.
# Only the consonant-led forms of the -ões plural are kept, which no English word carries.
MORPHOLOGY = re.compile(r"(cao|coes|soes|zoes|agem|idade|ancia|encia)$")

# Tier 3: verb heads. A function named for a Portuguese action is the single most common form of
# the defect, because the verb carries no domain meaning at all.
VERBS = {
    "criar", "buscar", "atualizar", "excluir", "deletar", "listar", "salvar", "enviar", "obter",
    "cadastrar", "consultar", "remover", "alterar", "gerar", "carregar", "inserir", "editar",
    "validar", "calcular", "processar", "tratar", "montar", "apagar", "pesquisar", "adicionar",
}

# Tier 4: nouns. Every entry must be a word that is NOT also an English word — see ENGLISH_COLLISIONS
# and the assertion below.
NOUNS = {
    "usuario", "usuarios", "senha", "pedido", "pedidos", "cliente", "clientes", "produto",
    "produtos", "endereco", "cidade", "telefone", "pagamento", "entrega", "veiculo", "veiculos",
    "motorista", "jogador", "jogadores", "arquivo", "arquivos", "sobrenome", "fatura",
    "cobranca", "cadastro", "empresa", "funcionario", "permissao", "tentativa", "quantidade",
    "preco", "desconto", "saldo", "corrida", "corridas", "compra", "venda", "estoque", "carrinho",
    "assinatura", "mensagem", "recibo", "apelido", "aniversario", "bairro", "estado", "codigo",
    # Added 2026-08-26 with the path tier (issue #95): the three words that name a *file* more often
    # than they name a variable in a Brazilian codebase, and the reason `servicos_pedido/` used to be
    # caught only through its second half. None collides with an English word — `calculus`, `service`
    # and `report` are the English forms, and the assertion below is what keeps that honest.
    "servico", "servicos", "calculo", "relatorio", "relatorios",
}
# `pasta` was here and was removed: the field score below found it firing on the English noun.


# Words that exist in both languages. Keeping them out of the lexicon is what makes the check
# usable; the assertion below stops a future contributor from quietly adding one back and turning
# the gate into noise.
ENGLISH_COLLISIONS = {
    # `pasta` earned its place here: it shipped in the lexicon and fired on the English noun in
    # vendored JavaScript during the first field score (970k lines, 2 hits, both false).
    "pasta",
    "data", "total", "real", "local", "custom", "media", "agenda", "area", "sensor", "motor",
    "favor", "valor", "nota", "mesa", "banana", "final", "normal", "material", "capital", "animal",
    "central", "digital", "global", "legal", "modal", "moral", "natural", "oral", "radio", "solo",
    "taxa", "via", "visa", "gene", "base", "casino", "extra", "gala", "logo", "mango", "opera",
    "piano", "radar", "regime", "salsa", "silo", "tempo", "torso", "vista",
}

# Proper names and handles that the morphology tier wrongly matches. Not English words, so they do
# not belong in ENGLISH_COLLISIONS, but not Portuguese either. This set grows only from a false
# positive observed in real code — never from imagination — and each entry names where it was seen.
# Seeds from the first field score (970k lines of vendored JavaScript): `sfrancia` (a GitHub
# handle), `valencia` (a place name), both matched by `-ancia`.
NOT_PORTUGUESE = {
    "sfrancia", "valencia", "francia", "provencia", "florencia",
}

_overlap = (VERBS | NOUNS) & (ENGLISH_COLLISIONS | NOT_PORTUGUESE)
assert not _overlap, (
    "lexicon contains words that are also English or known proper names: "
    + ", ".join(sorted(_overlap))
    + " — a word in both languages produces false positives and must stay out"
)

# Domain terms kept on purpose. Brazilian legal and regulatory instruments have no faithful English
# translation, and inventing one destroys traceability to the law, the regulator's schema and the
# payment provider's API. See `code-locale` for the rule that governs this list.
# Deliberately SHORT. This list is the only place a foreign word passes with no reviewer seeing it,
# so it holds unambiguous named instruments and nothing else. Anything else — a term that is
# arguably domain-specific, a term someone likes better in Portuguese — goes through the item's
# Glossary or an inline `locale-ok: <reason>`, where a human reads the reason. A broad auto-allow
# list is how "it is a domain term" stops meaning anything.
#
# Two exclusions worth naming:
#   - `simples` is NOT here. It is the ordinary adjective; only the compound `simples_nacional`
#     names the tax regime, and `simples = True` must not pass silently.
#   - Acronyms under MIN_SEGMENT (cpf, cep, pix, nfe, rg, sus, iss, cbo, mei, pis, ie, im) are not
#     listed: the length floor already lets them through, and listing them would suggest this set
#     is doing work it is not.
DOMAIN_KEEP = {
    "cnpj", "boleto", "nfse", "sefaz", "renavam", "crlv", "cofins", "icms", "cnae", "fgts",
    "inss", "nota_fiscal", "notafiscal", "simples_nacional",
}

# ── Language profiles ─────────────────────────────────────────────────────
# (line comment prefixes, block comment pairs, string quote sequences)
COMMENT_SYNTAX = {
    "python": (["#"], [('"""', '"""'), ("'''", "'''")], ['"""', "'''", '"', "'"]),
    "lua": (["--"], [("--[[", "]]")], ['"', "'", "[["]),
    "javascript": (["//"], [("/*", "*/")], ['"', "'", "`"]),
    "typescript": (["//"], [("/*", "*/")], ['"', "'", "`"]),
    "csharp": (["//"], [("/*", "*/")], ['"', "'"]),
    "sql": (["--"], [("/*", "*/")], ["'", '"']),
    "yaml": (["#"], [], ['"', "'"]),
    "json": ([], [], ['"']),
    "bash": (["#"], [], ['"', "'"]),
    # `'` is not a quote here: a lifetime (`&'static str`) opens one that never closes, and the rest of
    # the line would go unmeasured. See KNOWN LIMIT 18.
    "rust": (["//"], [("/*", "*/"), ('r##"', '"##'), ('r#"', '"#')], ['"']),
}

EXT_LANG = {
    ".py": "python", ".lua": "lua", ".js": "javascript", ".jsx": "javascript",
    ".mjs": "javascript", ".cjs": "javascript", ".ts": "typescript", ".tsx": "typescript",
    ".cs": "csharp", ".sql": "sql", ".yml": "yaml", ".yaml": "yaml", ".json": "json",
    ".sh": "bash", ".bash": "bash", ".rs": "rust",
}

FENCE_LANG = {
    "python": "python", "py": "python", "lua": "lua", "js": "javascript",
    "javascript": "javascript", "jsx": "javascript", "ts": "typescript",
    "typescript": "typescript", "tsx": "typescript", "csharp": "csharp", "cs": "csharp",
    "sql": "sql", "yaml": "yaml", "yml": "yaml", "json": "json", "bash": "bash", "sh": "bash",
    "rust": "rust", "rs": "rust",
}

# Keywords are not identifiers the author chose, so they never carry a locale decision.
KEYWORDS = {
    "def", "class", "return", "import", "from", "for", "while", "if", "else", "elif", "try",
    "except", "finally", "with", "pass", "raise", "yield", "lambda", "async", "await", "self",
    "none", "true", "false", "null", "local", "function", "end", "then", "nil", "require",
    "const", "let", "var", "new", "this", "export", "default", "interface", "type", "public",
    "private", "protected", "static", "void", "string", "int", "bool", "float", "select",
    "insert", "update", "delete", "create", "table", "where", "join", "index", "alter", "add",
    "column", "primary", "key", "foreign", "references", "not", "and", "or", "in", "is", "as",
    "impl", "enum", "usize", "isize",
}

# String literals that ARE the machine layer, re-added after literals are stripped.
PATH_LITERAL = re.compile(r"^/[a-z0-9\-/_{}:.]+$", re.I)
DDL_RE = re.compile(r"\b(create\s+table|alter\s+table|add\s+column|create\s+index)\b", re.I)

IDENT_RE = re.compile(r"[A-Za-z_À-ɏ][A-Za-z0-9_À-ɏ]*")
SEGMENT_SPLIT = re.compile(r"[_\-./]+")
CAMEL_SPLIT = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")


class Finding:
    def __init__(self, path: str, line: int, token: str, segment: str, tier: str,
                 advisory: bool = False):
        self.path, self.line, self.token, self.segment, self.tier = path, line, token, segment, tier
        self.advisory = advisory

    def render(self) -> str:
        if self.advisory:
            return (
                f"{self.path}:{self.line}: {self.token}  [{self.tier}: '{self.segment}']\n"
                f"    not in the English word list — if this is English, add it to "
                f"{PROGRAMMING_WORDS_FILE} or to {ALLOWLIST_FILE}; if it is not, rename it.\n"
                f"    advisory: this finding does not fail the run (see --gate-unknown)"
            )
        return (
            f"{self.path}:{self.line}: {self.token}  [{self.tier}: '{self.segment}']\n"
            f"    machine layer must be English (code-locale). If this name is correct as written, "
            f"add a reason:\n"
            f"      # locale-ok: <why this term has no faithful English name>\n"
            f"    or grandfather it in {ALLOWLIST_FILE}:\n"
            f"      {self.token}"
        )


class PathFinding(Finding):
    """A finding on the path itself — a directory name or the file's own name.

    Rendered apart from an identifier finding for one mechanical reason: a file name has nowhere to
    carry an inline `locale-ok:` comment, so the allowlist is the ONLY waiver available to it, and
    printing the inline form here would name a waiver the author cannot apply.
    """

    def __init__(self, path: str, token: str, segment: str, tier: str, advisory: bool = False):
        super().__init__(path, 0, token, segment, f"path-{tier}", advisory=advisory)

    def render(self) -> str:
        if self.advisory:
            return (
                f"{self.path}: {self.token}  [{self.tier}: '{self.segment}']\n"
                f"    not in the English word list — if this is English, add it to "
                f"{PROGRAMMING_WORDS_FILE}; if it is not, rename the file or grandfather the path "
                f"in {ALLOWLIST_FILE}.\n"
                f"    advisory: this finding does not fail the run (see --gate-unknown)"
            )
        return (
            f"{self.path}: {self.token}  [{self.tier}: '{self.segment}']\n"
            f"    file and directory names are machine layer and must be English (code-locale).\n"
            f"    A file name carries no inline waiver — grandfather the path or the segment in "
            f"{ALLOWLIST_FILE}:\n"
            f"      {self.path}"
        )


def _block_kind(delimiter: str) -> str:
    """The prose kind a block delimiter opens: the triple quotes are docstrings, a Rust raw string is a
    string, the rest comments."""
    if delimiter.startswith('"#'):
        return "string"
    return "docstring" if delimiter in ('\"\"\"', "'''") else "comment"


def split_prose(line: str, lang: str, state: "str | None" = None) -> "tuple[str, str | None, list]":
    """Split one line into its machine part and its prose fragments.

    Returns (code, new_state, fragments). `code` is exactly what `strip_prose()` has always
    returned — comments and string literals replaced by a single space, machine-layer literals kept
    — and `new_state` is the closing delimiter of a block still open at the end of the line, or
    None. The replacement **collapses**; it does not blank in place, so `code` is shorter than the
    line and column positions are NOT preserved: `a = "b"` (7 characters) comes back as `a =  `
    (5). Every consumer today reads only the line number — `scan_text()` reports `first_line +
    offset`, and `check-prose-locale.py` consumes the fragments — so nothing depends on the column.
    A caller that wants one has to change this function first; it will not find the column here.
    (The wording used to say "blanked", which reads as positional. Found by a property-based probe
    during the field proof of issue #222, filed as issue #227: a contract gap, not a defect.)
    `fragments` is
    what the identifier check used to throw away: a list of (kind, text) with `kind` in `comment`,
    `docstring`, `string`, in the order they appear. A triple-quoted block that opens after code on
    the same line is a `string`, not a `docstring`; the interior lines of any open block are yielded
    with the kind the delimiter implies, and the caller that tracks the block decides.

    Character-scanned rather than regex-replaced, because a '#' inside a string is not a comment
    and a quote inside a comment does not open a string.

    `state` carries an open block across lines: it is the closing delimiter still being waited for,
    or None. Line-at-a-time scanning was the original design and it was wrong — the interior lines
    of a `\"\"\"` docstring or a `/* */` block carry no delimiter at all, so they were read as code
    and every Portuguese word in them was flagged as an identifier. On one real Portuguese codebase
    that was 4219 of 4340 findings (see issue #85).
    """
    line_syntax, blocks, quotes = COMMENT_SYNTAX.get(lang, (["#"], [], ['"', "'"]))
    fragments: list = []

    if state is not None:                           # continuing a block opened on an earlier line
        close = line.find(state)
        if close == -1:
            fragments.append((_block_kind(state), line))
            return "", state, fragments             # the whole line is prose
        fragments.append((_block_kind(state), line[:close]))
        line = line[close + len(state):]            # resume scanning after the closer
        state = None

    out: list[str] = []
    i = 0
    while i < len(line):
        # Block openers are tested FIRST: `--[[` starts with the Lua line comment `--`, and `\"\"\"`
        # starts with the Python quote `"`. Checking either of those first would swallow the block.
        opener = next((o for o, _c in blocks if line.startswith(o, i)), None)
        if opener is not None:
            closer = next(c for o, c in blocks if o == opener)
            kind = _block_kind(closer)
            if kind == "docstring" and "".join(out).strip():
                kind = "string"                     # `x = """..."""` is a literal, not a docstring
            close = line.find(closer, i + len(opener))
            if close == -1:
                fragments.append((kind, line[i + len(opener):]))
                return "".join(out), closer, fragments   # block runs past this line
            fragments.append((kind, line[i + len(opener):close]))
            out.append(" ")
            i = close + len(closer)
            continue
        prefix = next((p for p in line_syntax if line.startswith(p, i)), None)
        if prefix is not None:
            fragments.append(("comment", line[i + len(prefix):]))
            break                                   # rest of the line is prose
        matched_quote = next((q for q in quotes if line.startswith(q, i)), None)
        if matched_quote:
            close = line.find(matched_quote, i + len(matched_quote))
            if close == -1:
                fragments.append(("string", line[i + len(matched_quote):]))
                break                               # unterminated: treat the remainder as prose
            body = line[i + len(matched_quote):close]
            fragments.append(("string", body))
            # A literal that is a route path or a DDL fragment IS the machine layer.
            if PATH_LITERAL.match(body) or DDL_RE.search(body):
                out.append(" " + body.replace("/", " ") + " ")
            else:
                out.append(" ")
            i = close + len(matched_quote)
            continue
        out.append(line[i])
        i += 1
    return "".join(out), state, fragments


def strip_prose(line: str, lang: str, state: "str | None" = None) -> "tuple[str, str | None]":
    """Remove comments and string literals — the prose layer — but keep machine-layer literals.

    A thin wrapper over `split_prose()`: same code, same state, the fragments dropped. Kept as the
    entry point this check and its callers have always used; the prose detector beside it
    (`check-prose-locale.py`) reads the fragments through the shared tokenizer instead of
    duplicating COMMENT_SYNTAX.

    Same caveat as `split_prose()`: a literal collapses to one space, so the returned line is
    shorter than the one given and carries no usable column.
    """
    code, new_state, _fragments = split_prose(line, lang, state)
    return code, new_state


def segments(identifier: str) -> list[str]:
    parts: list[str] = []
    for chunk in SEGMENT_SPLIT.split(identifier):
        if chunk:
            parts.extend(p for p in CAMEL_SPLIT.split(chunk) if p)
    return parts


def deaccent(word: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))


def classify(segment: str) -> "str | None":
    """Return the tier name that fires on this whole segment, or None."""
    raw = segment.lower()
    if len(raw) < MIN_SEGMENT:
        return None
    if any(ord(c) > 127 for c in raw):
        return "non-ascii"
    if raw in DOMAIN_KEEP or raw in KEYWORDS or raw in NOT_PORTUGUESE:
        return None
    if raw in VERBS:
        return "pt-verb"
    if raw in NOUNS:
        return "pt-noun"
    if MORPHOLOGY.search(raw) and raw not in ENGLISH_COLLISIONS:
        return "pt-morphology"
    return None


# Vendored and generated code is not this project's machine layer, and minified bundles produce
# meaningless identifiers. Earned by the first field score: 7 of 9 findings came from
# `.vscode-test/` bundles, which is how a real signal gets buried.
VENDOR_PARTS = {
    "node_modules", ".venv", "venv", "vendor", "dist", "build", "out", ".vscode-test",
    "site-packages", "third_party", ".next", "__pycache__", "coverage",
}
MINIFIED_LINE = 400          # a source line this long is generated, not written


def is_vendored(path: Path) -> bool:
    return any(part in VENDOR_PARTS for part in path.parts) or ".min." in path.name


def is_minified(text: str) -> bool:
    return any(len(line) > MINIFIED_LINE for line in text.splitlines()[:200])


def load_allowlist(start: Path) -> set:
    allow: set = set()
    for parent in [start] + list(start.parents):
        f = parent / ALLOWLIST_FILE
        if f.is_file():
            for raw in f.read_text(encoding="utf-8").splitlines():
                token = raw.split("#", 1)[0].strip()
                if token:
                    allow.add(token)
            break
    return allow


def load_english(en_dict: "str | None" = None) -> set:
    """The English + programming vocabulary, loaded once per run.

    Lazy on purpose: the hook runs on every write, and a run with no candidate segment must not pay
    to decompress 367k words. An explicit --en-dict that cannot be read is an error, never a silent
    fall back to the bundled list — a check that quietly answers from a different source than the one
    the caller named is worse than one that stops.
    """
    global _english_cache
    if _english_cache is not None:
        return _english_cache
    here = Path(__file__).resolve().parent
    words: set = set()
    if en_dict:
        p = Path(en_dict)
        if not p.is_file():
            raise SystemExit(f"error: --en-dict {en_dict!r} is not a readable file")
        opener = gzip.open if p.suffix == ".gz" else open
        with opener(p, "rt", encoding="utf-8", errors="ignore") as fh:
            words.update(w.strip().lower() for w in fh if w.strip())
    else:
        bundled = here / ENGLISH_WORDS_FILE
        if bundled.is_file():
            with gzip.open(bundled, "rt", encoding="utf-8") as fh:
                words.update(w.strip() for w in fh if w.strip())
    prog = here / PROGRAMMING_WORDS_FILE
    if prog.is_file():
        for raw in prog.read_text(encoding="utf-8").splitlines():
            line = raw.split("#", 1)[0].strip().lower()
            if line:
                words.add(line)
    # Subtraction runs last, and it is what keeps a permissive imported list from silencing the
    # defect: measured 2026-08-26, 11 of 28 common Portuguese words were present in it.
    blocked = here / NOT_ENGLISH_FILE
    if blocked.is_file():
        for raw in blocked.read_text(encoding="utf-8").splitlines():
            line = raw.split("#", 1)[0].strip().lower()
            if line:
                words.discard(line)
    _english_cache = words
    return words


def is_english(segment: str, words: set) -> bool:
    """Known outright, or a compound of two known words.

    The compound rule is what keeps the curated list from becoming the same open-vocabulary chase the
    foreign lexicon already is: `selftest`, `allowlist`, `frontmatter` and `bytecode` are ordinary
    English twice over, and enumerating every such pairing by hand would never end.
    """
    seg = segment.lower()
    if seg in words:
        return True
    for i in range(3, len(seg) - 2):          # both halves at least 3 characters
        if seg[:i] in words and seg[i:] in words:
            return True
    return False


def project_relative(path: Path, root: "Path | None") -> Path:
    """The part of the path the scanned project owns.

    An absolute path carries segments the project never chose — the home directory, the mount point,
    the machine's own name — and scanning them reports on someone's user name rather than on code.
    Inside `root` the relative path is measured; outside it, only the file's own name. `root=None`
    means the caller already handed a project-relative path (diff mode does).
    """
    if root is None:
        return path
    try:
        return path.resolve().relative_to(root.resolve())
    except (ValueError, OSError):
        return Path(path.name)


def path_parts(rel: Path) -> list:
    """Directory names plus the file's own name with its suffix chain removed.

    The suffix is stripped by splitting on the FIRST dot rather than with `Path.stem`, because
    `.d.ts` and `.spec.ts` leave a second suffix behind that would be scanned as a name segment.
    """
    name = rel.name.split(".", 1)[0]
    return [p for p in (*rel.parts[:-1], name) if p]


def advisory_for(token: str, segs: list, allow: set, english: "set | None") -> "tuple | None":
    """The closed-world question, asked only where the foreign lexicon stayed silent.

    One segment produces at most one finding: a `pt-*` tier already spoke for this token, so the
    advisory never doubles up on it — high confidence is what the reader should see first.
    """
    if english is None:
        return None
    for seg in segs:
        low = seg.lower()
        if len(low) < MIN_SEGMENT or not low.isalpha() or not low.isascii():
            continue
        if low in DOMAIN_KEEP or low in KEYWORDS or low in allow or seg in allow:
            continue
        if not is_english(low, english):
            return token, seg
    return None


def scan_path(path: Path, allow: set, root: "Path | None" = None,
              english: "set | None" = None) -> list:
    """Check the path itself — the artifact class the doctrine names first and the check used to skip.

    Every exclusion that protects identifiers protects a path segment too (vendored trees, the
    length floor, kept domain terms, the allowlist), so the two halves cannot drift apart.
    """
    if is_vendored(path):
        return []
    rel = project_relative(path, root)
    rel_str = str(rel)
    if rel_str in allow or rel_str.lower() in allow:
        return []
    findings = []
    for part in path_parts(rel):
        if part in allow or part.lower() in allow or part.lower() in DOMAIN_KEEP:
            continue
        hit = False
        for seg in segments(part):
            tier = classify(seg)
            if tier == "non-ascii" and deaccent(seg).lower() in DOMAIN_KEEP:
                continue
            if tier:
                findings.append(PathFinding(rel_str, part, seg, tier))
                hit = True
                break
        if not hit:
            advisory = advisory_for(part, segments(part), allow, english)
            if advisory:
                findings.append(PathFinding(rel_str, advisory[0], advisory[1], "en-unknown",
                                            advisory=True))
    return findings


def scan_text(text: str, lang: str, path: str, allow: set, first_line: int = 1,
              english: "set | None" = None, only: "dict | None" = None) -> list:
    """Findings of one body. `only` restricts them to the line numbers it holds; the other lines are read
    just for the block they may open or close, so a one-line edit of a huge file stays cheap."""
    findings = []
    lines = text.splitlines()
    openers = [opener for opener, _closer in COMMENT_SYNTAX[lang][1]]
    state: "str | None" = None                       # open block carried across lines
    for offset, raw in enumerate(lines):
        lineno = first_line + offset
        if only is not None and lineno not in only:
            if (state in raw) if state else any(opener in raw for opener in openers):
                state = strip_prose(raw, lang, state)[1]
            continue
        code, state = strip_prose(raw, lang, state)
        if WAIVER_RE.search(raw):
            continue                                 # waived with a stated reason
        prev = lines[offset - 1] if offset else ""
        if WAIVER_RE.search(prev):
            continue                                 # waiver on the preceding line
        for match in IDENT_RE.finditer(code):
            token = match.group(0)
            if token in allow or token.lower() in allow:
                continue
            if token.lower() in DOMAIN_KEEP:
                continue
            hit = False
            for seg in segments(token):
                tier = classify(seg)
                if tier == "non-ascii" and deaccent(seg).lower() in DOMAIN_KEEP:
                    continue
                if tier:
                    findings.append(Finding(path, lineno, token, seg, tier))
                    hit = True
                    break
            if not hit:
                advisory = advisory_for(token, segments(token), allow, english)
                if advisory:
                    findings.append(Finding(path, lineno, advisory[0], advisory[1], "en-unknown",
                                            advisory=True))
    return findings


# ── Input modes ───────────────────────────────────────────────────────────
FENCE_RE = re.compile(r"^([ \t]*)```(\w*)\n(.*?)^\1```", re.S | re.M)


def scan_markdown_fences(path: Path, allow: set, english: "set | None" = None) -> list:
    """Only language-tagged fences. An untagged fence may be prose — see KNOWN LIMIT 8."""
    text = path.read_text(encoding="utf-8")
    findings = []
    for m in FENCE_RE.finditer(text):
        lang = FENCE_LANG.get(m.group(2).lower())
        if not lang:
            continue
        indent = m.group(1)
        body = m.group(3)
        if indent:
            body = "\n".join(
                line[len(indent):] if line.startswith(indent) else line
                for line in body.splitlines()
            )
        first = text[: m.start(3)].count("\n") + 1
        findings.extend(scan_text(body, lang, str(path), allow, first_line=first, english=english))
    return findings


def new_version(path: str, added: dict, root: Path, blob: str = "") -> "str | None":
    """The text of the file a diff describes, when the tree around `root` holds that same version.

    Diff paths are relative to the repository root, so the directory holding `.git` is tried first; a diff
    made with `--relative` is not, so `root` and each directory between the two follow (issue #433). Every
    added line has to be in the file at its own number: another file with the same relative path, a staged
    hunk whose file was edited again, or a diff read in another checkout is not the version described. When
    more than one file passes, `blob`, the id the diff's `index` line gives the new version, picks the exact
    one; without a match the first stands. The unchanged lines are no condition: one of them edited after
    `git add` would hide the right file."""
    bases = [root, *root.parents]
    top = next((n for n, base in enumerate(bases) if (base / ".git").exists()), None)
    if top is not None:
        bases = [bases[top], *bases[:top]]
    first = None
    for base in bases:
        candidate = base / path
        try:
            if not candidate.is_file() or candidate.is_symlink():
                continue
            data = candidate.read_bytes()
        except OSError:
            continue
        body = data.decode("utf-8", errors="replace")
        lines = body.splitlines()
        if all(n <= len(lines) and lines[n - 1] == text.rstrip("\r") for n, text in added.items()):
            first = body if first is None else first
            # lean: SHA-1 ids only -> hash with SHA-256 too when a repository uses that object format
            for raw in (data, data.replace(b"\r\n", b"\n")):      # `core.autocrlf` stores LF, the disk has CRLF
                digest = hashlib.sha1(b"blob %d\0" % len(raw) + raw, usedforsecurity=False).hexdigest()
                if blob and digest.startswith(blob):
                    return body
        if top is None:
            break                                    # outside a repository nothing says how far up to look
    return first


def scan_diff(stream, allow: set, english: "set | None" = None,
              vendored: "list | None" = None, skipped: "list | None" = None,
              root: "Path | None" = None) -> list:
    """Added lines only. This is what makes the rule adoptable in a legacy repository.

    Whether an added line is prose depends on what is above it: a line added in the middle of a docstring
    carries no delimiter, and the hunk may not show the opening one (issue #267). So the file itself is
    read, under `root` (the working directory by default), and its findings are kept only on the added
    lines. When the tree does not hold the version the diff describes, the added lines are scanned by
    themselves, hunk by hunk (KNOWN LIMIT 7).

    A `+++` path in a vendored or generated tree is skipped whole — path tier and added lines — and
    appended to `vendored` when the caller hands a list in, so the CLI can count it as skipped, not
    passed, the same way file mode does (KNOWN LIMIT 12). The decision is `is_vendored()` on the path
    alone: a diff carries no body for `is_minified()` to read.

    A file with added lines and no language profile is appended to `skipped` the same way: its path may
    have been measured, its lines were not, and a silent `findings: 0` would say they were."""
    root = Path.cwd() if root is None else Path(root).resolve()
    findings, path, lineno, lang = [], "<diff>", 0, None
    hunks: list = []                                 # the added (line number, text) pairs, per hunk
    blob, next_blob = "", ""                         # the new version's id; an `index` line precedes its file
    adds_file = False                                # the previous `--- ` header said /dev/null

    def flush() -> None:
        added = {n: text for hunk in hunks for n, text in hunk}
        if added:
            body = new_version(path, added, root, blob)
            if body is not None:
                findings.extend(scan_text(body, lang, path, allow, english=english, only=added))
            else:
                for hunk in filter(None, hunks):
                    # Scanned as a RUN, not line by line: a docstring opened on one added line closes
                    # on another (issue #85).
                    for f in scan_text("\n".join(text for _n, text in hunk), lang, path, allow, english=english):
                        f.line = hunk[f.line - 1][0] if f.line <= len(hunk) else f.line
                        findings.append(f)
        hunks.clear()

    for raw in stream:
        line = raw.rstrip("\n")
        m = re.match(r"index [0-9a-f,]+\.\.([0-9a-f]+)", line)
        if m:
            next_blob = m.group(1)                   # no `continue`: a piece of a cut line may read like this
        if line.startswith("--- "):
            # `--- /dev/null` is the diff's own statement that the file is being ADDED. The path
            # tier fires only there: a file that already exists would be reported on every diff
            # that touches it, and renaming it is the migration policy's call, not this check's.
            adds_file = line[4:].strip() == "/dev/null"
            continue
        if line.startswith("+++ "):
            flush()
            blob, next_blob = next_blob, ""
            candidate = line[4:].strip()
            if candidate.startswith("b/"):
                candidate = candidate[2:]
            path = candidate
            if is_vendored(Path(path)):
                # Same exclusion scan_path() and the file-mode CLI apply: not this project's machine
                # layer. `lang = None` keeps every `+` line of this file out of `hunks`, and the path
                # tier never runs — measured before this branch existed: a `node_modules/` hunk with
                # `const usuario = 1` produced two gating findings in --diff mode and none by path.
                lang = None
                if vendored is not None:
                    vendored.append(path)
                adds_file = False
                continue
            lang = EXT_LANG.get(Path(path).suffix.lower())
            if adds_file and path != "/dev/null":
                findings.extend(scan_path(Path(path), allow, english=english))
            adds_file = False
            continue
        if line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            lineno = int(m.group(1)) if m else 0
            hunks.append([])
            continue
        if line.startswith("+") and not line.startswith("+++"):
            if lang:
                if not hunks:
                    hunks.append([])
                hunks[-1].append((lineno, line[1:]))
            elif skipped is not None and path not in skipped and not is_vendored(Path(path)):
                skipped.append(path)
            lineno += 1
        # The whole text of the note: a piece of a line cut at a form feed has no sign and may start with `\`.
        # lean: a piece that is exactly that text is taken for it -> follow the counts of the `@@` line if one is met
        elif not line.startswith("-") and line.rstrip("\r") != NO_NEWLINE_NOTE:
            lineno += 1
    flush()
    return findings


# ── Self-test ─────────────────────────────────────────────────────────────
SELFTEST_HITS = [
    ("non-ascii", "python", "def validar_endereço(x):\n    return x\n"),
    ("pt-verb", "python", "def buscar_by_id(x):\n    return x\n"),
    ("pt-noun", "python", "usuario_count = 1\n"),
    ("pt-morphology", "python", "configuracao = {}\n"),
    ("pt-plural", "python", "permissoes = []\n"),
    ("route literal", "python", 'app.get("/api/v1/pedidos")\n'),
    # Guards the opposite failure of the #85 fix: a scanner that enters a block and never leaves
    # would report 0 everywhere and look perfect.
    ("resumes after block", "python",
     '"""\nDocstring em português com saldo e transação.\n"""\ndef buscar_usuario(x):\n    return x\n'),
    ("rust", "rust", "fn buscar_cliente() {}\n"),
    ("rust resumes after a raw string", "rust",
     'let body = r#"{"titulo":"a"}"#; let usuario = 1;\n'),
]

SELFTEST_CLEAN = [
    ("english code", "python", "def find_user_by_id(user_id):\n    return user_id\n"),
    ("BR domain term", "python", "class Customer:\n    cpf = ''\n    boleto_id = ''\n"),
    ("PT comment", "python", "# busca o usuario pelo endereco cadastrado\nuser = 1\n"),
    ("PT string value", "python", 'status = {"status": "pending", "label": "Pendente"}\n'),
    ("PT log message", "python", 'log.info("pedido criado com sucesso", extra={"order_id": 1})\n'),
    ("short segments", "python", "qtd = 1\nusr = 2\nend_at = 3\n"),
    ("english collisions", "python", "data_total = 1\nlocal_media = 2\nsensor_area = 3\n"),
    ("waived", "python", "# locale-ok: SEFAZ document, no faithful translation\nnota_fiscal_x = 1\n"),
    ("english suffixes", "typescript", "const vendorId = 1; const level = 2; const memento = 3;\n"),
    # Regression: `Does` ends in -oes. Found in the catalog by the first full run of this check.
    ("english -oes", "csharp", "Assert.That(x, Does.NotContain(y)); var shoes = 1; var heroes = 2;\n"),
    # Regression: both earned by the first field score over 970k lines of real code.
    ("english pasta", "javascript", "const pasta = require('pasta'); const pastaSauce = 1;\n"),
    ("proper name -ancia", "javascript", "const sfrancia = 1; const valencia = 2;\n"),
    ("PT lua comment", "lua", '-- cria o jogador\nlocal playerId = 1\n'),
    # Regression for #85: interior lines of a multi-line block carry no delimiter. Scanning them
    # line-by-line produced 4219 of 4340 findings on one real Portuguese codebase.
    ("PT python docstring", "python",
     '"""\nAtualiza o cadastro do usuario e devolve a transação.\nVerifica o saldo.\n"""\nx = 1\n'),
    ("PT js block comment", "typescript",
     "/*\n * calcula o saldo do usuario\n * verifica a transação\n */\nconst total = 1;\n"),
    ("PT lua block comment", "lua",
     "--[[\n  cria o jogador e devolve a permissão\n]]\nlocal playerId = 1\n"),
    ("PT rust comments", "rust",
     "//! Módulo do usuário.\n/// Busca o cliente.\n// saldo do pedido\n/* transação\n do usuário */\nstruct Order;\n"),
    ("rust lifetime", "rust", "#[derive(Serialize)]\npub fn name() -> &'static str { \"usuário\" }\n"),
    ("rust raw strings", "rust",
     'let a = r#"{"usuario":"café"}"#;\nlet b = r##"um "#pedido"# aqui"##;\nlet c = r#"\n  senha do usuário\n"#;\n'),
]


SELFTEST_PATH_HITS = [
    ("pt-noun dir", "servicos_pedido/shipping.py"),
    ("pt-verb file", "orders/calcular_frete.py"),
    ("pt-morphology file", "app/configuracao.ts"),
    # `.xlsx` has no language profile, so the content scanner never opens this file. The lexicon
    # word is deliberate: `relatorio` was tried first and is NOT in the lexicon (KNOWN LIMIT 2),
    # which would have made this case prove nothing about the path tier.
    ("no language profile", "reports/cadastro_mensal.xlsx"),
    ("double suffix", "orders/pedido.spec.ts"),
]

SELFTEST_PATH_CLEAN = [
    ("english path", "orders/shipping_cost.py"),
    ("vendored PT path", "node_modules/servicos_pedido/calculo.js"),
    ("short segments", "usr/qtd/end.py"),
    ("english collisions", "data/media/local_total.py"),
    ("BR domain term", "invoices/nota_fiscal.py"),
    ("dotfile", "orders/.eslintrc.json"),
]


SELFTEST_EN_UNKNOWN = [
    ("pt noun outside the lexicon", "prazo_final = 1\n", True),
    ("pt noun the imported list carried", "chave_acesso = 2\n", True),
    ("english identifier", "shipping_cost = 3\n", False),
    ("english compound", "selftest_allowlist = 4\n", False),
    ("programming vocabulary", "argv_stdin_rglob = 5\n", False),
    ("both-language word stays silent", "data_local_total = 6\n", False),
]


def selftest_english() -> list:
    """The closed-world tier: fires on what it does not know, silent on English and on our vocabulary."""
    failed = []
    words = load_english()
    for name, src, should_fire in SELFTEST_EN_UNKNOWN:
        got = [f for f in scan_text(src, "python", "<selftest>", set(), english=words) if f.advisory]
        ok = bool(got) == should_fire
        label = "en-hit" if should_fire else "en-clean"
        mark = ("CAUGHT " if got else "MISSED ") if should_fire else ("CLEAN  " if not got else "FALSE+ ")
        print(f"  {mark} {label}/{name}")
        if not ok:
            failed.append(f"{label}/{name}")
    # An advisory must never double up on a segment the foreign lexicon already gated.
    both = scan_text("pedido_id = 1\n", "python", "<selftest>", set(), english=words)
    if len(both) != 1 or both[0].advisory:
        failed.append("en-clean/no double finding on a pt-* hit")
    print(f"  {'CLEAN  ' if len(both) == 1 and not both[0].advisory else 'FAILED '} en-clean/one segment, one finding")
    return failed


def selftest_paths() -> list:
    """The path tier, exercised through the same public entry point the CLI uses."""
    failed = []
    for name, rel in SELFTEST_PATH_HITS:
        got = scan_path(Path(rel), set())
        print(f"  {'CAUGHT ' if got else 'MISSED '} path-hit/{name}")
        if not got:
            failed.append(f"path-hit/{name}")
    for name, rel in SELFTEST_PATH_CLEAN:
        got = scan_path(Path(rel), set())
        print(f"  {'CLEAN  ' if not got else 'FALSE+ '} path-clean/{name}")
        if got:
            failed.append(f"path-clean/{name} -> {got[0].token}:{got[0].segment}")
    # The allowlist is the only waiver a file name has; prove it actually silences one.
    waived = scan_path(Path("servicos_pedido/shipping.py"), {"servicos_pedido/shipping.py"})
    print(f"  {'CLEAN  ' if not waived else 'FALSE+ '} path-clean/allowlisted path")
    if waived:
        failed.append("path-clean/allowlisted path")
    waived_seg = scan_path(Path("servicos_pedido/shipping.py"), {"servicos_pedido"})
    print(f"  {'CLEAN  ' if not waived_seg else 'FALSE+ '} path-clean/allowlisted segment")
    if waived_seg:
        failed.append("path-clean/allowlisted segment")
    # Diff mode: an ADDED Portuguese path fires, a MODIFIED one with the same path does not.
    added = scan_diff(io.StringIO(
        "--- /dev/null\n+++ b/servicos_pedido/shipping.py\n@@ -0,0 +1 @@\n+x = 1\n"), set())
    print(f"  {'CAUGHT ' if added else 'MISSED '} path-hit/diff adds file")
    if not added:
        failed.append("path-hit/diff adds file")
    modified = scan_diff(io.StringIO(
        "--- a/servicos_pedido/shipping.py\n+++ b/servicos_pedido/shipping.py\n"
        "@@ -1 +1,2 @@\n x = 1\n+y = 2\n"), set())
    print(f"  {'CLEAN  ' if not modified else 'FALSE+ '} path-clean/diff modifies existing file")
    if modified:
        failed.append("path-clean/diff modifies existing file")
    # Diff mode counts a file it has no profile for, once, and only when it adds a line (issue #262).
    unread: list = []
    found = scan_diff(io.StringIO(
        "--- a/Cargo.toml\n+++ b/Cargo.toml\n@@ -1 +1,3 @@\n x = 1\n+usuario = 2\n+senha = 3\n"
        "--- a/old.toml\n+++ b/old.toml\n@@ -1,2 +1 @@\n x = 1\n-y = 2\n"
        "--- a/gone.toml\n+++ /dev/null\n@@ -1 +0,0 @@\n-x = 1\n"), set(), skipped=unread)
    ok = not found and unread == ["Cargo.toml"]
    print(f"  {'CLEAN  ' if ok else 'FAILED '} path-clean/diff adds lines to a file with no profile (skipped, counted)")
    if not ok:
        failed.append("path-clean/diff file with no profile")
    # Diff mode applies the vendored exclusion to the whole file, not only to its path: the added
    # lines below are Portuguese on purpose, and before issue #172 they were measured.
    skipped: list = []
    vendored = scan_diff(io.StringIO(
        "--- /dev/null\n+++ b/node_modules/servicos_pedido/calculo.js\n"
        "@@ -0,0 +1,2 @@\n+const usuario = 1;\n+function calcularFrete() {}\n"), set(), vendored=skipped)
    ok = not vendored and skipped == ["node_modules/servicos_pedido/calculo.js"]
    print(f"  {'CLEAN  ' if ok else 'FALSE+ '} path-clean/diff adds vendored file (skipped, counted)")
    if not ok:
        failed.append("path-clean/diff adds vendored file")
    return failed


# (name, extension, the block's opening, a line of prose inside it, its closing, a Portuguese identifier)
SELFTEST_OPEN_BLOCKS = [
    ("python double quotes", "py", '"""Module.', "A instalação fica desconhecida.", '"""', "usuario_count = 1"),
    ("python single quotes", "py", "'''Module.", "A instalação fica desconhecida.", "'''", "usuario_count = 1"),
    ("block comment", "ts", "/* Module.", "A instalação fica desconhecida.", "*/", "const usuario = 1;"),
    ("lua block comment", "lua", "--[[ Module.", "A instalação fica desconhecida.", "]]", "local usuario = 1"),
]


def selftest_open_blocks() -> list:
    """--diff on a line added inside a block the hunk does not show the opening of (issue #267)."""
    failed = []

    def claim(name: str, ok: bool) -> None:
        print(f"  {'OK     ' if ok else 'FAILED '} diff-block/{name}")
        if not ok:
            failed.append(f"diff-block/{name}")

    with tempfile.TemporaryDirectory(prefix="identifier-locale-selftest-") as td:
        root = Path(td)
        for name, ext, opening, prose, closing, code in SELFTEST_OPEN_BLOCKS:
            lines = [opening, "one", "two", "three", "four", prose, closing, code]
            diff = (f"--- a/x.{ext}\n+++ b/x.{ext}\n@@ -3,4 +3,6 @@\n two\n three\n four\n"
                    f"+{prose}\n {closing}\n+{code}\n")
            (root / f"x.{ext}").write_text("\n".join(lines) + "\n", encoding="utf-8")
            got = scan_diff(io.StringIO(diff), set(), root=root)
            claim(f"{name}: the prose is silent, the identifier after it is reported at its line",
                  [f.line for f in got] == [8])
        below = root / "pkg"
        below.mkdir()
        claim("the file is found from a directory below the root",
              [f.line for f in scan_diff(io.StringIO(diff), set(), root=below)] == [8])
        (root / f"x.{ext}").write_text("\n".join(["another version", *lines]) + "\n", encoding="utf-8")
        claim("another version of the file is not trusted: the added lines are read by themselves",
              [f.line for f in scan_diff(io.StringIO(diff), set(), root=root)][:1] == [6])
        (root / "e.py").write_text('"""Module.\none\nA instalação fica.\nedited later\n"""\nusuario_count = 1\n',
                                   encoding="utf-8")
        claim("an unchanged line edited after the diff does not hide the file",
              [f.line for f in scan_diff(io.StringIO(
                  '--- a/e.py\n+++ b/e.py\n@@ -1,4 +1,6 @@\n """Module.\n one\n+A instalação fica.\n two\n """\n'
                  '+usuario_count = 1\n'), set(), root=root)] == [6])
        (root / "c.py").write_text('"""Module.\ntext\n"""\nq = 1\x0cindex 1..2\nusuario_count = 1\n', encoding="utf-8")
        claim("the rest of a line cut at a form feed is counted, also when it starts with `index`",
              [f.line for f in scan_diff(io.StringIO(
                  '--- a/c.py\n+++ b/c.py\n@@ -1,3 +1,5 @@\n+"""Module.\n text\n """\n q = 1\nindex 1..2\n'
                  '+usuario_count = 1\n'), set(), root=root)] == [6])
        (root / "l.py").write_bytes('"""Module.\nA instalação fica.\n'.encode() + b'cora\xe7\xe3o\n"""\n')
        claim("a byte outside UTF-8 in the file does not stop the check",
              not scan_diff(io.StringIO('--- a/l.py\n+++ b/l.py\n@@ -1 +1,2 @@\n """Module.\n+A instalação fica.\n'),
                            set(), root=root))
        (root / "u.py").write_text('"""\nusuario_count = 1\n"""\n', encoding="utf-8")
        (below / "u.py").write_text("zero = 0\na = 1\nusuario_count = 1\n", encoding="utf-8")
        claim("outside a repository the search ends at the first file found",
              [f.line for f in scan_diff(io.StringIO('--- a/u.py\n+++ b/u.py\n@@ -1 +1,2 @@\n a = 1\n'
                                                     '+usuario_count = 1\n'), set(), root=below)] == [2])
        (root / "w.py").write_text("# locale-ok: name fixed by the payment provider\nusuario_count = 1\n")
        claim("a waiver already in the file covers the line added below it",
              not scan_diff(io.StringIO("--- a/w.py\n+++ b/w.py\n@@ -1 +1,2 @@\n # locale-ok: name fixed by the"
                                        " payment provider\n+usuario_count = 1\n"), set(), root=root))
    return failed


# (name, whether the paths are relative to the subfolder, the file changed, the other file, the changed file's id,
#  its line ending on disk)
SELFTEST_TWIN_PATHS = [
    ("the other file does not hold the change", False, "block", "other", "", "\n"),
    ("the other file holds the same added lines, inside a block", False, "code", "twin", "", "\n"),
    ("an id that matches no file leaves the first one", False, "block", "other", "4444444", "\n"),
    ("relative paths, the other file does not hold the change", True, "block", "other", "", "\n"),
    # The id is what `git hash-object` answers for the body, never computed here.
    ("relative paths, the other file holds the same added lines", True, "code", "twin", "7f4c31b", "\n"),
    ("the same, with a character outside ASCII", True, "accented", "twin", "9bbe9a4", "\n"),
    ("the same, with CRLF on disk and LF in the repository", True, "code", "twin", "7f4c31b", "\r\n"),
]
SELFTEST_TWIN_BODIES = {
    "block": ['"""Module.', "one", "A instalação fica desconhecida.", "two", '"""', "usuario_count = 1"],
    "code": ["a = 1", "b = 1", "usuario_count = 1", "c = 1", "d = 1", "usuario_total = 2"],
    "twin": ['"""Module.', "one", "usuario_count = 1", "two", '"""', "usuario_total = 2"],
    "accented": ["# ação", "b = 1", "usuario_count = 1", "c = 1", "d = 1", "usuario_total = 2"],
    "other": ["other = 1"],
}


def selftest_twin_paths() -> list:
    """--diff with two files of the same relative path, one at the root and one in a subfolder (issue #433)."""
    failed = []
    for name, relative, changed, other, blob, newline in SELFTEST_TWIN_PATHS:
        body = SELFTEST_TWIN_BODIES[changed]
        want = [6] if changed == "block" else [3, 6]
        diff = (f"index 1111111..{blob} 100644\n" if blob else "") + "--- a/x.py\n+++ b/x.py\n@@ -1,4 +1,6 @@\n"
        diff += "".join(f"{'+' if n in (3, 6) else ' '}{text}\n" for n, text in enumerate(body, 1))
        # A second file in the same diff: its id must not be taken for the first one's.
        diff += "index 2222222..3333333 100644\n--- a/last.py\n+++ b/last.py\n@@ -1 +1,2 @@\n first = 1\n+second = 2\n"
        with tempfile.TemporaryDirectory(prefix="identifier-locale-selftest-") as td:
            top = Path(td)
            below = top / "pkg"
            (below / "deep").mkdir(parents=True)
            (top / ".git").mkdir()
            here, there = (below, top) if relative else (top, below)
            (here / "x.py").write_bytes((newline.join(body) + newline).encode())
            (there / "x.py").write_text("\n".join(SELFTEST_TWIN_BODIES[other]) + "\n", encoding="utf-8")
            # Paths relative to the subfolder mean nothing at the root.
            for root in (below, below / "deep") if relative else (top, below, below / "deep"):
                ok = [f.line for f in scan_diff(io.StringIO(diff), set(), root=root)] == want
                where = root.relative_to(top).as_posix()
                print(f"  {'OK     ' if ok else 'FAILED '} diff-twin/{name}, from {where}")
                if not ok:
                    failed.append(f"diff-twin/{name}, from {where}")
    return failed


# (name, the changed file's body or None when the tree does not hold it, the hunk, the lines reported)
SELFTEST_FINAL_NEWLINE = [
    ("old version without one: the prose is silent, the identifier below it is reported at its line",
     '"""Module.\none\ntwo\nA instalação fica aqui.\n"""\nusuario_count = 1\n',
     '@@ -1,3 +1,6 @@\n """Module.\n one\n-two"""\n\\ No newline at end of file\n+two\n+A instalação fica aqui.\n'
     '+"""\n+usuario_count = 1\n', [6]),
    ("old version without one, file not in the tree: the added lines keep their numbers", None,
     '@@ -1,2 +1,3 @@\n x = 1\n-y = 2\n\\ No newline at end of file\n+y = 2\n+usuario_count = 1\n', [3]),
    ("new version without one: nothing changes", '"""Module.\nA instalação fica aqui.\n"""\nusuario_count = 1',
     '@@ -1,2 +1,4 @@\n """Module.\n+A instalação fica aqui.\n """\n+usuario_count = 1\n'
     '\\ No newline at end of file\n', [4]),
    ("neither version has one", '"""Module.\nA instalação fica aqui.\n"""\nusuario_count = 1',
     '@@ -1,2 +1,4 @@\n """Module.\n-"""\n\\ No newline at end of file\n+A instalação fica aqui.\n+"""\n'
     '+usuario_count = 1\n\\ No newline at end of file\n', [4]),
    ("a line of the file with the text of the note is counted, unchanged or added",
     '"""\n\\ No newline at end of file\n\\ No newline at end of file\n"""\nusuario_count = 1\n',
     '@@ -1,3 +1,5 @@\n """\n \\ No newline at end of file\n+\\ No newline at end of file\n """\n'
     '+usuario_count = 1\n', [5]),
    ("the rest of a line cut at a form feed is counted, also when it starts with a backslash",
     '"""Module.\ntext\n"""\nq = 1\x0c\\ rest\nusuario_count = 1\n',
     '@@ -1,4 +1,5 @@\n """Module.\n text\n """\n q = 1\n\\ rest\n+usuario_count = 1\n', [6]),
    ("the rest of a cut line that only begins with the text of the note is counted", None,
     '@@ -1,2 +1,3 @@\n q = 1\n\\ No newline at end of file, as git writes it\n y = 2\n+usuario_count = 1\n', [4]),
    ("a patch saved with CRLF", None,
     '@@ -1 +1,2 @@\r\n-y = 2\r\n\\ No newline at end of file\r\n+y = 2\r\n+usuario_count = 1\r\n', [2]),
]


def selftest_final_newline() -> list:
    """--diff on a file with no line break at its end: git's note is not a line of the file (issue #442)."""
    failed = []
    for name, body, hunk, want in SELFTEST_FINAL_NEWLINE:
        with tempfile.TemporaryDirectory(prefix="identifier-locale-selftest-") as td:
            if body is not None:
                (Path(td) / "x.py").write_text(body, encoding="utf-8")
            got = [f.line for f in scan_diff(io.StringIO(f"--- a/x.py\n+++ b/x.py\n{hunk}"), set(), root=Path(td))]
        print(f"  {'OK     ' if got == want else 'FAILED '} diff-newline/{name}")
        if got != want:
            failed.append(f"diff-newline/{name} -> {got}")
    return failed


def selftest() -> int:
    failed = []
    for name, lang, src in SELFTEST_HITS:
        got = scan_text(src, lang, "<selftest>", set())
        status = "CAUGHT " if got else "MISSED "
        print(f"  {status} hit/{name}")
        if not got:
            failed.append(f"hit/{name}")
    for name, lang, src in SELFTEST_CLEAN:
        got = scan_text(src, lang, "<selftest>", set())
        status = "CLEAN  " if not got else "FALSE+ "
        print(f"  {status} clean/{name}")
        if got:
            failed.append(f"clean/{name} -> {got[0].token}:{got[0].segment}")
    failed.extend(selftest_paths())
    failed.extend(selftest_english())
    failed.extend(selftest_open_blocks())
    failed.extend(selftest_twin_paths())
    failed.extend(selftest_final_newline())
    print()
    if failed:
        print("selftest FAILED: " + "; ".join(failed))
        return 1
    print(
        f"selftest OK: {len(SELFTEST_HITS)} content tiers fire, {len(SELFTEST_CLEAN)} clean cases "
        f"stay silent, {len(SELFTEST_PATH_HITS) + 1} path tiers fire, "
        f"{len(SELFTEST_PATH_CLEAN) + 5} path cases stay silent, "
        f"{sum(1 for c in SELFTEST_EN_UNKNOWN if c[2])} en-unknown tiers fire, "
        f"{sum(1 for c in SELFTEST_EN_UNKNOWN if not c[2]) + 1} en-unknown cases stay silent, "
        f"{len(SELFTEST_OPEN_BLOCKS) + 7} added lines judged by the block they sit in, "
        f"{len(SELFTEST_TWIN_PATHS)} pairs of files with one relative path told apart, "
        f"{len(SELFTEST_FINAL_NEWLINE)} diffs of a file with no final line break numbered right"
    )
    return 0


# ── CLI ───────────────────────────────────────────────────────────────────
def main(argv: "list[str] | None" = None) -> int:
    ap = argparse.ArgumentParser(add_help=True, description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--diff", metavar="FILE", help="read a unified diff ('-' for stdin)")
    ap.add_argument("--stdin", action="store_true", help="read one file body from stdin")
    ap.add_argument("--lang", help="language for --stdin")
    ap.add_argument("--markdown-fences", action="store_true",
                    help="scan language-tagged fences inside .md files")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--en-dict", metavar="PATH",
                    help="word list to answer 'is this English?' instead of the bundled one")
    ap.add_argument("--gate-unknown", action="store_true",
                    help="make en-unknown findings fail the run (default: advisory)")
    ap.add_argument("--no-english", action="store_true",
                    help="skip the English tier entirely (only the pt-* tiers run)")
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()

    allow = load_allowlist(Path.cwd())
    english = None if args.no_english else load_english(args.en_dict)
    findings: list = []
    skipped: list = []
    vendored: list = []

    if args.diff:
        stream = sys.stdin if args.diff == "-" else open(args.diff, encoding="utf-8")
        findings.extend(scan_diff(stream, allow, english, vendored=vendored, skipped=skipped))
    elif args.stdin:
        lang = EXT_LANG.get("." + (args.lang or ""), args.lang)
        if lang not in COMMENT_SYNTAX:
            print(f"skipped: stdin (unknown language {args.lang!r})")
            return 0
        findings.extend(scan_text(sys.stdin.read(), lang, "<stdin>", allow, english=english))
    else:
        targets: list = []
        for p in args.paths:
            path = Path(p)
            if path.is_dir():
                targets.extend(sorted(path.rglob("*.md")) if args.markdown_fences
                               else sorted(f for f in path.rglob("*") if f.is_file()))
            else:
                targets.append(path)
        root = Path.cwd()
        for path in targets:
            if args.markdown_fences:
                if path.suffix.lower() == ".md":
                    findings.extend(scan_markdown_fences(path, allow, english))
                continue
            if is_vendored(path):
                vendored.append(str(path))
                continue
            # The path tier runs BEFORE the language test on purpose: a file type with no language
            # profile still has a name, and skipping the whole file would let `relatorio.xlsx` and
            # `cadastro.tf` through the one check that can read them.
            findings.extend(scan_path(path, allow, root, english))
            lang = EXT_LANG.get(path.suffix.lower())
            if not lang:
                skipped.append(str(path))
                continue
            body = path.read_text(encoding="utf-8")
            if is_minified(body):
                vendored.append(str(path))
                continue
            findings.extend(scan_text(body, lang, str(path), allow, english=english))

    gating = [f for f in findings if not f.advisory]
    advisory = [f for f in findings if f.advisory]
    for f in gating + advisory:
        print(f.render())
    print(f"\nfindings: {len(gating)}")
    if advisory:
        state = "gating (--gate-unknown)" if args.gate_unknown else "advisory — they do not fail this run"
        print(f"  en-unknown: {len(advisory)} segment(s) not in the English word list — {state}")
    if skipped:
        print(f"  skipped (no language profile): {len(skipped)} file(s) — reviewed by hand, not passed")
    if vendored:
        print(f"  skipped (vendored/generated/minified): {len(vendored)} file(s) — not this project's machine layer")
    return 1 if gating or (args.gate_unknown and advisory) else 0


if __name__ == "__main__":
    sys.exit(main())

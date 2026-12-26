## 2.4.0

- Adds the column `priority` to `tickets`, with a default. Runs once, on the first start.
- 2.3.x does not read a database that 2.4.0 has already changed. Restore a copy to go back.
- `export --since` takes tickets created or changed after a time, and `import` adds or replaces them. Both exist since 2.2.0 and use the same format in both versions.

## 2.3.1

- Fixes the sort order of the closed list.

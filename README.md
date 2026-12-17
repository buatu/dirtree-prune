# dirtree-prune

A small tool I built while learning Python's pathlib. It walks a directory
and prints a tree, but stops at a depth limit, hides names you do not care
about, and can skip files above or below a size threshold. Handy when a
checkout has huge build folders and you only want the shape of the source.

## What it does

- Prints one line per entry, two spaces per level, `|--` before each name.
- `--depth` counts levels below the starting directory; the default is 3.
- `--ignore` can be repeated. `.git`, `node_modules` and `__pycache__` are
  always skipped, so you do not have to list them every time.
- `--max-size` drops files larger than the limit; `--min-size` drops files
  smaller than it. Sizes accept plain bytes, `k`, or `m` (`512k`, `2M`).
- Unreadable directories are shown once with an `(unreadable)` marker
  instead of crashing the walk.
- `--no-size` turns off the size column when you only want names.

## Usage

```sh
python dirtree.py . --depth 3 --ignore dist --max-size 2M
```

```
my-project
|-- README.md  1.4K
|-- dirtree.py  3.9K
|-- pyproject.toml  240B
|-- tests/
  |-- test_dirtree.py  2.6K
```

Exit codes are simple: `0` when the walk finishes, `2` for a bad depth
value or a missing starting directory. Errors go to stderr.

## Caveats

- Symlinks are listed but not followed, which keeps loops out of the walk.
- Sizes come from `stat()` on regular files only; directories print `0`.
- Output is plain text. No colour, no JSON, no sorting flags yet.

## Tests

```sh
python -m unittest discover -s tests -t .
```

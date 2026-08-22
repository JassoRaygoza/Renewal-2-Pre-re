"""Block-level reader/writer for rAthena's YAML databases.

A full YAML parser is deliberately NOT used. The database files carry embedded
scripts in '|' blocks, useful comments, and a field order that matters when
reading them by hand. Re-parsing and re-emitting all of that would destroy that
information and risk subtle semantic changes.

Instead the work happens at BLOCK level: each entry runs from a '  - Id: N'
line to just before the next one. The block is copied verbatim and only the
scalar lines of the fields being converted are rewritten. Everything else --
scripts, Jobs, Locations, comments -- comes out byte for byte identical.
"""
import re
from dataclasses import dataclass, field

ENTRY_RE = re.compile(r"^  - Id:\s*(\d+)")
# A top-level scalar field inside an entry: exactly four spaces.
FIELD_RE = re.compile(r"^    (\w+):\s*(.*?)\s*$")


@dataclass
class Entry:
    """One database entry (an item, a monster...) with its original lines."""
    id: int
    lines: list[str]
    fields: dict[str, str] = field(default_factory=dict)

    def get_int(self, name: str, default: int = 0) -> int:
        raw = self.fields.get(name)
        if raw is None:
            return default
        try:
            return int(raw)
        except ValueError:
            return default

    def has_nested(self, name: str) -> bool:
        """True if the entry has a nested key (e.g. 'Locations')."""
        return any(re.match(rf"^    {name}:\s*$", line) for line in self.lines)

    def nested_keys(self, name: str) -> list[str]:
        """Child keys of a nested map, e.g. those of 'Locations'."""
        out, inside = [], False
        for line in self.lines:
            if re.match(rf"^    {name}:\s*$", line):
                inside = True
                continue
            if inside:
                match = re.match(r"^      (\w+):", line)
                if match:
                    out.append(match.group(1))
                elif line.strip() and not line.startswith("      "):
                    break
        return out

    def nested_list(self, name: str) -> list[tuple[dict[str, str], list[str]]]:
        """Parse a nested SEQUENCE, e.g. 'Drops'.

        Returns a list of (fields, lines) -- one tuple per element. The lines
        are kept verbatim so the chosen ones can be re-emitted without
        reformatting anything:

            Drops:                        <- header, not returned
              - Item: Boody_Red           <- element 0, starts with '      - '
                Rate: 70                  <-   continues at 8 spaces
              - Item: Scorpion_Card       <- element 1
                Rate: 1
        """
        out: list[tuple[dict[str, str], list[str]]] = []
        inside = False
        for line in self.lines:
            if re.match(rf"^    {name}:\s*$", line):
                inside = True
                continue
            if not inside:
                continue
            if line.strip() and not line.startswith("      "):
                break  # the nested block is over
            match = re.match(r"^      - (\w+):\s*(.*?)\s*$", line)
            if match:
                out.append(({match.group(1): match.group(2)}, [line]))
                continue
            match = re.match(r"^        (\w+):\s*(.*?)\s*$", line)
            if match and out:
                out[-1][0][match.group(1)] = match.group(2)
                out[-1][1].append(line)
        return out

    def field_block(self, name: str) -> list[str] | None:
        """Verbatim lines of a top-level field, children included.

        Works the same for a scalar ('    Type: Magic') and for a block
        ('    Unit:' plus everything hanging off it). Returns None if absent.

        The field ends at the first line indented four spaces or less; blank
        lines in the middle are kept, because they can belong to a '|' block
        scalar.
        """
        out, inside = [], False
        for line in self.lines:
            if re.match(rf"^    {name}:(\s|$)", line):
                inside = True
                out.append(line)
                continue
            if not inside:
                continue
            if line.startswith("      ") or not line.strip():
                out.append(line)
            else:
                break
        while out and not out[-1].strip():
            out.pop()
        return out or None

    def nested_line(self, name: str, key: str) -> str | None:
        """Verbatim line of one sub-key of a nested map (six spaces)."""
        inside = False
        for line in self.lines:
            if re.match(rf"^    {name}:\s*$", line):
                inside = True
                continue
            if not inside:
                continue
            match = re.match(rf"^      {key}:\s*(.*?)\s*$", line)
            if match:
                return line
            if line.strip() and not line.startswith("      "):
                break
        return None

    def rewrite(self, changes: dict[str, int],
                insert_after: dict[str, str] | None = None) -> list[str]:
        """The lines with the fields in `changes` rewritten.

        Only top-level scalar lines are touched. `None` as a value deletes the
        line.

        A field the entry does NOT carry is INSERTED. That is needed: the
        Attack/Attack2 conversion (R4) has to write the damage maximum even on
        renewal monsters that only carry 'Attack', because renewal stores no
        maximum. Without inserting, those monsters would load with atk2 = 0 and
        battle.cpp:2484 (rnd_value, which also swaps the ends around) would end
        up rolling damage between 0 and their minimum: half of what it should
        be.

        `insert_after` says which field to put it behind -- {"Attack2":
        "Attack"} -- so the block still reads well by hand. It is purely
        cosmetic: in YAML the key order of a mapping means nothing, so if the
        reference field is absent it goes at the end.
        """
        out, seen = [], set()
        for line in self.lines:
            match = FIELD_RE.match(line)
            if match and match.group(1) in changes:
                name = match.group(1)
                seen.add(name)
                value = changes[name]
                if value is None:      # None = delete the line
                    continue
                out.append(f"    {name}: {value}")
            else:
                out.append(line)

        for name, value in changes.items():
            if name in seen or value is None:
                continue
            reference = (insert_after or {}).get(name)
            position = len(out)
            if reference:
                for i, line in enumerate(out):
                    match = FIELD_RE.match(line)
                    if match and match.group(1) == reference:
                        position = i + 1
                        break
            out.insert(position, f"    {name}: {value}")
        return out


def read_entries(path: str) -> tuple[list[str], dict[int, Entry]]:
    """Returns (header_lines, {id: Entry}).

    The header is everything before the first entry (licence, docs, Header:,
    Body:).
    """
    lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
    header, entries = [], {}
    current = None
    for line in lines:
        match = ENTRY_RE.match(line)
        if match:
            current = Entry(id=int(match.group(1)), lines=[line])
            entries[current.id] = current
            continue
        if current is None:
            header.append(line)
        else:
            current.lines.append(line)

    for entry in entries.values():
        # trim the blank lines at the end of the block
        while entry.lines and not entry.lines[-1].strip():
            entry.lines.pop()
        for line in entry.lines:
            match = FIELD_RE.match(line)
            if match:
                entry.fields[match.group(1)] = match.group(2)
    return header, entries


def read_blocks(path: str) -> tuple[list[str], list[list[str]]]:
    """Split the Body into blocks without assuming what the key is.

    read_entries() works for databases indexed by '  - Id: N'. The job and
    skill_tree ones use other keys -- '  - Job: <name>' or a '  - Jobs:'
    sub-map with several jobs per block -- so here the split is only on the
    top-level dash and the caller decides how to read the key.
    """
    lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
    header, blocks, current = [], [], None
    started = False
    for line in lines:
        if not started:
            header.append(line)
            if line.rstrip() == "Body:":
                started = True
            continue
        if line.rstrip() == "Footer:":
            break
        if line.startswith("  - "):
            current = [line]
            blocks.append(current)
        elif current is not None:
            current.append(line)
    for block in blocks:
        while block and not block[-1].strip():
            block.pop()
    return header, blocks


def write_db(path: str, doc_header: str, entries_lines: list[list[str]],
             db_type: str, version: int,
             imports: list[str] | None = None) -> int:
    """Write a database file with header, body and an optional Footer/Imports.

    `imports` chains other files through 'Footer: Imports:', which is what
    allows arbitrary file names -- see YamlDatabase::parseImports in
    src/common/database.cpp:176-186.
    """
    out = [doc_header.rstrip("\n"), "",
           "Header:", f"  Type: {db_type}", f"  Version: {version}", ""]
    if entries_lines:
        out.append("Body:")
        for block in entries_lines:
            out.extend(block)
    if imports:
        out += ["", "Footer:", "  Imports:"]
        for path_ in imports:
            out.append(f"    - Path: {path_}")
    out.append("")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(out))
    return len(entries_lines)

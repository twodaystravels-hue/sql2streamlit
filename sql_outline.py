"""Outline a Snowflake SQL file using text rules. This is a guide, not a full parser.
Usage: python sql_outline.py query.sql"""
import re
import sys


def clean(sql):
    """Blank comments and hide string contents, keeping line numbers."""
    out, strings, i = [], [], 0
    while i < len(sql):
        two = sql[i:i + 2]
        if two in ("--", "//"):
            j = sql.find("\n", i)
            j = len(sql) if j < 0 else j
            i = j
        elif two == "/*":
            j = sql.find("*/", i + 2)
            j = len(sql) if j < 0 else j + 2
            out.append("\n" * sql[i:j].count("\n"))
            i = j
        elif sql[i] == "'":
            j = i + 1
            while j < len(sql):
                if sql[j] == "'" and sql[j + 1:j + 2] == "'":
                    j += 2
                elif sql[j] == "'":
                    break
                else:
                    j += 1
            strings.append((sql.count("\n", 0, i) + 1, sql[i + 1:j]))
            out.append("''" + "\n" * sql[i:j].count("\n"))
            i = j + 1
        else:
            out.append(sql[i])
            i += 1
    return "".join(out), strings


def main(path):
    raw = open(path, encoding="utf-8-sig").read()
    s, strings = clean(raw)
    at = lambda m: s.count("\n", 0, m.start()) + 1
    name = r'(?:"[^"]+"|[\w$]+)(?:\s*\.\s*(?:"[^"]+"|[\w$]+)){0,2}'
    ctes = [(at(m), m[1]) for m in re.finditer(r'(?:\bWITH(?:\s+RECURSIVE)?|,)\s*("[^"]+"|[\w$]+)\s*(?:\([^()]*\)\s*)?AS\s*\(', s, re.I)]
    cte_names = {n.strip('"').upper() for _, n in ctes}
    tables = {}
    # Drop FROM used inside EXTRACT or TRIM so columns are not mistaken for tables.
    src = re.sub(r"\b(EXTRACT|TRIM)\s*\([^()]*\)", lambda m: "\n" * m[0].count("\n"), s, flags=re.I)
    for m in re.finditer(rf'(?<!DISTINCT )\b(?:FROM|JOIN|USING)\s+({name})(?!\s*\()', src, re.I):
        t = re.sub(r"\s", "", m[1])
        if t.strip('"').upper() not in cte_names and t.upper() not in ("LATERAL", "TABLE", "VALUES", "SELECT"):
            tables.setdefault(t, src.count("\n", 0, m.start()) + 1)
    joins = [(at(m), " ".join(m[0].split())) for m in re.finditer(
        rf'\b(?:(?:LEFT|RIGHT|FULL|INNER|CROSS|NATURAL)\s+(?:OUTER\s+)?)?JOIN\s+(?:LATERAL\s+)?{name}', s, re.I)]
    writes = [(at(m), " ".join(m[0].split())) for m in re.finditer(
        r'\b(CREATE\s+(?:OR\s+REPLACE\s+)?(?:(?:TEMP|TEMPORARY|TRANSIENT|DYNAMIC|SECURE)\s+)*(?:TABLE|VIEW|PROCEDURE|TASK)|INSERT\s+(?:OVERWRITE\s+)?INTO|MERGE\s+INTO|DELETE\s+FROM|UPDATE\s+[\w.$"]+\s+SET|TRUNCATE|DROP\s+\w+)\b', s, re.I)]
    filters = []
    for m in re.finditer(r'\b(WHERE|HAVING|QUALIFY)\b', s, re.I):
        depth, j = 0, m.end()
        while j < len(s):
            if s[j] == "(":
                depth += 1
            elif s[j] == ")":
                depth -= 1
                if depth < 0:
                    break
            elif s[j] == ";" or (depth == 0 and re.match(r'\b(GROUP\s+BY|ORDER\s+BY|HAVING|QUALIFY|LIMIT|UNION|WHERE)\b', s[j:], re.I) and not s[j - 1].isalnum()):
                break
            j += 1
        first = s.count("\n", 0, m.start())
        last = s.count("\n", 0, j)
        original = " ".join(" ".join(raw.splitlines()[first:last + 1]).split())
        filters.append((first + 1, original[:180] + ("..." if len(original) > 180 else "")))
    risks = []
    for pat, why in [(r'\bSELECT\s+(?:\w+\.)?\*', "SELECT *; output can change with source"),
                     (r'\bNOT\s+IN\s*\(', "NOT IN; check NULL behaviour"),
                     (r'\bSELECT\s+DISTINCT\b', "DISTINCT; ask why duplicates exist"),
                     (r'\bCURRENT_(DATE|TIMESTAMP)\b', "Depends on run time and session"),
                     (r'\bCROSS\s+JOIN\b', "CROSS JOIN; confirm row growth"),
                     (r'\bBETWEEN\b', "BETWEEN; check inclusive end and timestamps")]:
        risks += [(at(m), why) for m in re.finditer(pat, s, re.I)]
    dates = [(ln, v) for ln, v in strings if re.search(r"\d{4}-\d\d-\d\d|\d\d/\d\d/\d{4}", v)]
    print(f"# SQL outline\n\nLines: {len(raw.splitlines())}. Text rules only; confirm each item.")

    def section(title, items):
        print(f"\n## {title}")
        for ln, x in sorted(items) or []:
            print(f"- Line {ln}: {x}")
        if not items:
            print("- None found")

    section("CTEs", ctes)
    section("Possible source or target tables", [(ln, t) for t, ln in tables.items()])
    section("Joins", joins)
    section("Filters", filters)
    section("Writes or side effects", writes)
    section("Fixed dates", dates)
    section("Points to check", risks)
    section("Lines mentioning a possible secret", [(i, "[value hidden]") for i, l in enumerate(raw.splitlines(), 1)
                                                      if re.search(r"password|secret_key|api_key|token\s*=|private_key", l, re.I)])
    print("\nStill needed: grain, keys, business reasons, owner, schedule and measured results.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

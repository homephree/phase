#!/usr/bin/env python3
"""Generates every view.

Views of the schema are Markdown pages with Mermaid diagrams, which GitHub draws in place. They are drawn here, not by
`gulliver view`, because a PHASe link is an owned reference and Gulliver's schema view draws only relationship types:

  views/README.md                    the overview: the concerns and how they connect, one thread through them, and an index
  views/concerns/<concern>.md        one per concern of the core: its classes, every reference in or out, and the profile classes of each kind
  views/profiles/<profile>.md        one per profile: its classes, what each is a kind of, its values and references

Views of the examples are drawn by `gulliver view`, as YAML and HTML:

  examples/<name>/<name>.view.*      one per example

    python tools/gen_views.py           write them
    python tools/gen_views.py --check   write nothing; fail if any is missing, stale or left over
"""
import csv
import io
import re
import sys
import tempfile
from pathlib import Path

from common import CORE_CONCERNS, ROOT, examples, profiles, read, run, write

ANY = "Any element"
MIXINS = ["phase-abstraction", "phase-actual", "phase-time"]

# One question that crosses six concerns, drawn on the overview. Each step is checked against the schema, and the core
# example's test `the-executive-thread` asks it of a model.
THREAD = [("Objective", "addresses", "Need"), ("Strategy", "achieves", "Objective"), ("Programme", "delivers", "Strategy"),
          ("Programme", "hasOption", "Option"), ("Programme", "hasProject", "Project"), ("Project", "delivers", "System"),
          ("Project", "ownedBy", "Owner")]

Q_CLASSES = """SELECT ?c ?package ?description ?parent ?relationship WHERE { ?c a rdfs:Class .
  OPTIONAL { ?c gul:package ?package } OPTIONAL { ?c rdfs:comment ?description } OPTIONAL { ?c rdfs:subClassOf ?parent }
  OPTIONAL { ?c a gul:RelationshipType . BIND("yes" AS ?relationship) } }"""
Q_PROPERTIES = """SELECT ?c ?path ?description ?target ?datatype ?min ?max WHERE { ?s sh:targetClass ?c ; sh:property ?b . ?b sh:path ?path .
  FILTER (?path NOT IN (gul:source, gul:target))
  OPTIONAL { ?b sh:description ?description } OPTIONAL { ?b sh:class ?target } OPTIONAL { ?b sh:datatype ?datatype }
  OPTIONAL { ?b sh:minCount ?min } OPTIONAL { ?b sh:maxCount ?max } }"""
Q_ENUMS = "SELECT ?c ?path ?value WHERE { ?s sh:targetClass ?c ; sh:property ?b . ?b sh:path ?path ; sh:in ?l . ?l rdf:rest*/rdf:first ?value }"
Q_ENDS = """SELECT ?c ?end ?target WHERE { ?s sh:targetClass ?c ; sh:property ?b . ?b sh:path ?end .
  FILTER (?end IN (gul:source, gul:target)) { ?b sh:class ?target } UNION { ?b sh:or ?l . ?l rdf:rest*/rdf:first ?alt . ?alt sh:class ?target } }"""


def local(iri):
    return re.split(r"[#/]", iri)[-1]


def slug(name):
    return name.lower().replace(" and ", "-").replace(" ", "-")


def query(target, sparql, own):
    code, out = run("query", target, *(["--own"] if own else []), "--sparql", " ".join(sparql.split()), "--format", "csv")
    if code != 0:
        sys.exit(f"gulliver query {target} failed:\n{out}")
    return list(csv.DictReader(io.StringIO(out)))


def order_in(text, names, start=0, pattern="name: {}"):
    """Names in the order they are written in a schema file (a query returns them in no order)."""
    def at(n):
        m = re.search(re.escape(pattern.format(n)) + r"\b", text[start:])
        return m.start() if m else len(text)
    return sorted(names, key=lambda n: (at(n), n))


def load(target, files, own=True):
    """The classes and relationship types a schema declares: {name: {package, description, parents, props, ...}}."""
    text = "\n".join(read(f) for f in files)
    things = {}
    for r in query(target, Q_CLASSES, own):
        t = things.setdefault(local(r["c"]), {"package": r["package"], "description": r["description"], "parents": [], "props": {},
                                              "relationship": bool(r["relationship"]), "source": [], "target": []})
        if r["parent"] and local(r["parent"]) not in t["parents"]:
            t["parents"].append(local(r["parent"]))
    for r in query(target, Q_PROPERTIES, own):
        if local(r["c"]) in things:
            things[local(r["c"])]["props"][local(r["path"])] = {
                "description": r["description"], "target": local(r["target"]) if r["target"] else None,
                "datatype": local(r["datatype"]) if r["datatype"] else None, "required": r["min"] == "1", "many": r["max"] != "1", "values": []}
    for r in query(target, Q_ENUMS, own):
        p = things.get(local(r["c"]), {"props": {}})["props"].get(local(r["path"]))
        if p is not None:
            p["values"].append(r["value"])
    for r in query(target, Q_ENDS, own):
        if local(r["c"]) in things and local(r["target"]) not in things[local(r["c"])][local(r["end"])]:
            things[local(r["c"])][local(r["end"])].append(local(r["target"]))
    ordered = {}
    for name in order_in(text, things, pattern="- name: {}"):
        t = things[name]
        m = re.search(r"- name: " + re.escape(name) + r"\b", text)
        start = m.start() if m else 0
        t["props"] = {p: t["props"][p] for p in order_in(text, t["props"], start)}
        for p in t["props"].values():
            p["values"] = order_in(text, p["values"], pattern="{}")
        t["parents"] = order_in(text, t["parents"], start, pattern="{}")
        t["source"], t["target"] = sorted(t["source"]), sorted(t["target"])
        ordered[name] = t
    return ordered


def comment(path, prefix):
    """The rest of the first header comment line that starts `# <prefix>`."""
    for line in read(path).splitlines():
        if line.startswith(f"# {prefix}"):
            return line[len(prefix) + 2:].strip()
    sys.exit(f"{path}: no '# {prefix}' line")


def stakeholders(concern):
    """The `Stakeholders:` line of the concern's viewpoint."""
    for line in read(f"viewpoints/phase-{slug(concern)}.viewpoint.yaml").splitlines():
        if line.strip().startswith("Stakeholders:"):
            return line.split(":", 1)[1].strip().rstrip(".")
    return ""


def capital(text):
    return text[:1].upper() + text[1:]


class Schemas:
    def __init__(self):
        core_files = [f"schemas/core/{slug(c)}.schema.yaml" for c in CORE_CONCERNS] + ["schemas/core/element.schema.yaml"]
        self.core = load("@phase", core_files)
        self.mixins = {}
        for m in MIXINS:
            self.mixins.update({k: v for k, v in load(f"@{m}", [f"schemas/mixins/{m}.schema.yaml"]).items() if k not in self.core})
        self.profiles = {p: load(f"@{p}", [f"schemas/profiles/{p}.schema.yaml"]) for p in profiles()}
        self.about = {c: comment(f"schemas/core/{slug(c)}.schema.yaml", "Concern:") for c in CORE_CONCERNS}

    def concern_of(self, cls):
        return self.core[cls]["package"] if cls in self.core else None

    def kinds(self, cls):
        """The class and every core class it is a kind of."""
        out, todo = [], [cls]
        while todo:
            c = todo.pop()
            if c in self.core and c not in out:
                out.append(c)
                todo += self.core[c]["parents"]
        return out


# ---- Mermaid

def edge_lines(edges, arrow="-->"):
    """One arrow per pair of classes, its labels stacked."""
    pairs = {}
    for s, label, t in edges:
        pairs.setdefault((s, t), []).append(label)
    return [f'    {s} {arrow}|"{"<br/>".join(labels)}"| {t}' for (s, t), labels in pairs.items()]


def mermaid(frames, edges, kind_edges=(), direction="LR", outside=(), loose=()):
    """frames: [(title, [class, ...])]. Classes in `outside` are drawn dashed; `loose` classes sit in no frame."""
    lines = ["```mermaid", f"flowchart {direction}"]
    lines += [f'    {c}(["{c}"])' for c in loose]
    for i, (title, classes) in enumerate(frames):
        lines.append(f'    subgraph f{i}["{title}"]')
        lines += [f'        {c}["{c}"]' for c in classes]
        lines.append("    end")
    lines += edge_lines(edges) + edge_lines(kind_edges, "-.->")
    if outside:
        lines.append("    classDef outside stroke-dasharray: 4 3")
        lines.append(f"    class {','.join(outside)} outside")
    return "\n".join(lines + ["```"])


def frames_for(s, classes, first=None):
    """Core classes grouped into a frame per concern, in the core's order; `first` is the concern drawn first."""
    order = ([first] if first else []) + [c for c in CORE_CONCERNS if c != first]
    return [(f"«Concern» {c}", [k for k in s.core if k in classes and s.core[k]["package"] == c]) for c in order
            if any(s.core[k]["package"] == c for k in classes if k in s.core)]


# ---- Tables

KINDS = {"string": "text", "decimal": "number", "integer": "whole number", "boolean": "yes or no", "date": "date"}


def cell(text):
    return (text or "").replace("|", "\\|").replace("\n", " ")


def values_cell(t):
    out = []
    for name, p in t["props"].items():
        if p["target"]:
            continue
        kind = "one of " + ", ".join(p["values"]) if p["values"] else KINDS.get(p["datatype"], p["datatype"] or "")
        out.append(f"`{name}` ({kind}{', required' if p['required'] else ''})")
    return "<br/>".join(out)


def references_cell(t, link):
    return "<br/>".join(f"`{name}` → {link(p['target'])}" for name, p in t["props"].items() if p["target"])


def core_link(s, cls, here=None, up=""):
    concern = s.concern_of(cls)
    if not concern or concern == here:
        return f"`{cls}`"
    return f"[`{cls}`]({up}{slug(concern)}.md)"


HOW_TO_READ = ("**How to read it.** A frame groups classes and is titled with its kind in guillemets. A solid arrow is a reference: "
               "it is owned by the class at its tail, and its label is the name used in a model. A dashed arrow reads \"is a kind of\". "
               "A class drawn with a dashed border belongs to another page.")
GENERATED = "<!-- Generated by tools/gen_views.py from the schemas. Do not edit: change the schema and run the tool. -->"


def concern_page(s, concern):
    own = [c for c in s.core if s.core[c]["package"] == concern]
    edges, kind_edges, shown = [], [], set(own)
    for c, t in s.core.items():
        for name, p in t["props"].items():
            if p["target"] and (c in own or p["target"] in own):
                edges.append((c, name, p["target"]))
                shown |= {c, p["target"]}
        for parent in t["parents"]:
            if parent != "Element" and (c in own or parent in own):
                kind_edges.append((c, "is a kind of", parent))
                shown |= {c, parent}
    by_kind = {}
    for prof, things in s.profiles.items():
        for name, t in things.items():
            for parent in t["parents"]:
                if parent in own:
                    by_kind.setdefault(parent, []).append(f"[`{name}`](../profiles/{prof}.md)")
    link = lambda k: core_link(s, k, concern)
    lines = [GENERATED, f"# {concern}", "", f"The {concern} concern of the PHASe core: {s.about[concern]}", "",
             f"**Who looks at it:** {stakeholders(concern)}.", "",
             mermaid(frames_for(s, shown, concern), edges, kind_edges, outside=[c for c in s.core if c in shown and c not in own], loose=["Element"] if "Element" in shown else []), "",
             HOW_TO_READ + (" `Element` stands for any class: every class is a kind of it." if "Element" in shown else ""), "",
             "## Classes", "", "| Class | What it is | Text | References |", "|---|---|---|---|"]
    for c in own:
        t = s.core[c]
        what = t["description"] + "".join(f" A kind of {link(p)}." for p in t["parents"] if p != "Element")
        lines.append(f"| `{c}` | {cell(what)} | {values_cell(t)} | {references_cell(t, link)} |")
    lines += ["", "Every class is also an `Element`, so it has a `name`, may have a `description`, and may be `evidencedBy` a `Claim` "
              "([overview](../README.md#every-class-is-an-element))."]
    incoming = [(c, name, p["target"]) for c, t in s.core.items() for name, p in t["props"].items()
                if p["target"] in own and c not in own]
    if incoming:
        lines += ["", "## Pointed at from other concerns", "", "| From | Reference | To |", "|---|---|---|"]
        lines += [f"| {link(c)} | `{name}` | `{t}` |" for c, name, t in incoming]
    if by_kind:
        lines += ["", "## Profile classes of these kinds", "", "A profile class is a kind of a core class, so it can be used wherever that class can.", "",
                  "| Core class | Profile classes |", "|---|---|"]
        lines += [f"| `{c}` | {', '.join(by_kind[c])} |" for c in own if c in by_kind]
    return "\n".join(lines) + "\n"


def profile_title(prof):
    """('Digital', 'specialist', 'Digital, data and technology, ...') from the schema's first comment line."""
    name, about = comment(f"schemas/profiles/{prof}.schema.yaml", "PHASe profile:").split(".", 1)
    label, audience = name.rsplit(",", 1)
    return capital(label.strip()), audience.strip(), about.strip()


def profile_page(s, prof):
    things = s.profiles[prof]
    classes = {k: v for k, v in things.items() if not v["relationship"]}
    relationships = {k: v for k, v in things.items() if v["relationship"]}
    label, audience, about = profile_title(prof)
    package = next(iter(classes.values()))["package"]
    link = lambda k: core_link(s, k, up="../concerns/")
    edges, kind_edges, core_shown = [], [], set()
    for c, t in classes.items():
        for parent in t["parents"]:
            if parent in s.core and parent != "Element":
                kind_edges.append((c, "is a kind of", parent))
                core_shown.add(parent)
        for pname, p in t["props"].items():
            if p["target"]:
                edges.append((c, pname, p["target"]))
                if p["target"] in s.core:
                    core_shown.add(p["target"])
    for r, t in relationships.items():
        for src in t["source"]:
            for tgt in t["target"]:
                edges.append((src, f"«relationship» {r}", tgt))
                core_shown |= {k for k in (src, tgt) if k in s.core}
    frames = [(f"«Profile» {package}", list(classes))] + frames_for(s, core_shown)
    example = prof[len("phase-"):]
    lines = [GENERATED, f"# {label} profile", "", f"`{prof}`, {audience}. {about}", "",
             mermaid(frames, edges, kind_edges, outside=[c for c in s.core if c in core_shown], loose=["Element"] if "Element" in core_shown else []), "",
             HOW_TO_READ + (" `Element` stands for any class: every class is a kind of it." if "Element" in core_shown else ""), "",
             "## Classes", "", "| Class | A kind of | What it is | Values | References |", "|---|---|---|---|---|"]
    for c, t in classes.items():
        kinds = [link(p) if p in s.core and p != "Element" else f"`{p}`" + (" (mixin)" if p in s.mixins else "") for p in t["parents"]]
        lines.append(f"| `{c}` | {', '.join(kinds)} | {cell(t['description'])} | {values_cell(t)} | {references_cell(t, link)} |")
    if relationships:
        lines += ["", "## Relationship types", "", "A link is a relationship type, not a reference, only when it has properties of its own.", "",
                  "| Relationship | From | To | What it is | Values | References |", "|---|---|---|---|---|---|"]
        for r, t in relationships.items():
            ends = [", ".join(link(k) for k in t[e]) for e in ("source", "target")]
            lines.append(f"| `{r}` | {ends[0]} | {ends[1]} | {cell(t['description'])} | {values_cell(t)} | {references_cell(t, link)} |")
    used = [m for m in s.mixins if any(m in t["parents"] for t in classes.values())]
    if used:
        lines += ["", "## Mixins applied", "", "A class that applies a mixin also carries the mixin's values ([overview](../README.md#mixins)).", ""]
        lines += [f"- `{m}`: {s.mixins[m]['description']} Adds {values_cell(s.mixins[m]).replace('<br/>', ', ')}." for m in used]
    lines += ["", "## Example", "", f"[examples/{example}/](../../examples/{example}/) uses every class, value and reference here, with made-up names. "
              f"Its drawing is [{example}.view.html](../../examples/{example}/{example}.view.html)."]
    return "\n".join(lines) + "\n"


def overview(s):
    crossing = {}   # concern to concern: the references that cross
    for c, t in s.core.items():
        for name, p in t["props"].items():
            if not p["target"]:
                continue
            a, b = s.concern_of(c) or ANY, s.concern_of(p["target"]) or ANY
            if a != b and name not in crossing.setdefault((a, b), []):
                crossing[(a, b)].append(name)
    lines = ["```mermaid", "flowchart LR"]
    for i, c in enumerate(CORE_CONCERNS):
        members = "<br/>".join(k for k in s.core if s.core[k]["package"] == c)
        lines.append(f'    c{i}["<b>{c}</b><br/>{members}"]')
    lines.append(f'    c{len(CORE_CONCERNS)}(["<b>{ANY}</b>"])')
    boxes = CORE_CONCERNS + [ANY]
    for (a, b), names in crossing.items():
        label = "<br/>".join(", ".join(names[i:i + 2]) for i in range(0, len(names), 2))
        lines.append(f'    c{boxes.index(a)} -->|"{label}"| c{boxes.index(b)}')
    concerns = "\n".join(lines + ["```"])

    for src, name, tgt in THREAD:
        p = next((s.core[k]["props"][name] for k in s.kinds(src) if name in s.core[k]["props"]), None)   # its own or inherited
        if not p or p["target"] not in s.kinds(tgt):
            sys.exit(f"the overview's thread is out of date: {src}.{name} does not point at {tgt}")
    nodes = list(dict.fromkeys(k for src, _, tgt in THREAD for k in (src, tgt)))
    thread = "\n".join(["```mermaid", "flowchart LR"] + [f'    {k}["«{s.concern_of(k)}»<br/>{k}"]' for k in nodes]
                       + [f'    {src} -->|"{name}"| {tgt}' for src, name, tgt in THREAD] + ["```"])

    element = s.core["Element"]
    out = [GENERATED, "# PHASe: the views", "",
           "These pages draw the PHASe schema: the core concern by concern, and each profile. They are generated from the schemas by "
           "`python tools/gen_views.py`, and CI fails if one is out of date.", "",
           "## The concerns and how they connect", "",
           f"The core has {len(s.core) - 1} classes under seven concerns. Each box is a concern with its classes. An arrow says that a class in one "
           "concern owns a reference to a class in another, and its label names those references. "
           f"The rounded box, {ANY}, is for a reference that may start from or point at a class of any concern.", "", concerns, "",
           "## One thread through the concerns", "",
           "One question an executive asks crosses six concerns: for a need, which objective addresses it, which strategy achieves that, "
           "which option was chosen, which system is delivered, and who answers for it. Each arrow is a reference in the core, and the kind above each class is its concern. "
           "The core example answers it ([core.test.yaml](../examples/core/core.test.yaml)).", "", thread, "",
           "## The core, concern by concern", "", "| Concern | What it covers | Who looks at it | Classes |", "|---|---|---|---|"]
    for c in CORE_CONCERNS:
        members = ", ".join(f"`{k}`" for k in s.core if s.core[k]["package"] == c)
        out.append(f"| [{c}](concerns/{slug(c)}.md) | {cell(capital(s.about[c]))} | {capital(stakeholders(c))} | {members} |")
    out += ["", "## Every class is an Element", "", f"`Element`: {element['description']} It gives every class:", ""]
    out += [f"- `{n}`{' → `' + p['target'] + '`' if p['target'] else ''}{' (required)' if p['required'] else ''}: {p['description']}" for n, p in element["props"].items()]
    out += ["", "## The profiles", "", "A profile adds the classes a specialism needs. Each is a kind of a core class, and carries the figures and dates the core leaves as text.", "",
            "| Profile | For | Classes |", "|---|---|---|"]
    for prof, things in s.profiles.items():
        label, audience, _ = profile_title(prof)
        out.append(f"| [{label}](profiles/{prof}.md) | {audience} | {', '.join(f'`{k}`' for k, v in things.items() if not v['relationship'])} |")
    out += ["", "## Mixins", "", "A mixin is a small set of values that a profile class applies. Nothing is typed as a mixin alone.", "",
            "| Mixin | What it says | Values |", "|---|---|---|"]
    out += [f"| `{m}` | {cell(t['description'])} | {values_cell(t)} |" for m, t in s.mixins.items()]
    out += ["", "## Examples", "", "Each example is a small made-up model with its own drawing: the [core](../examples/core/) and one per profile, under [examples/](../examples/)."]
    return "\n".join(out) + "\n"


# ---- Writing and checking

def schema_views():
    s = Schemas()
    pages = {"views/README.md": overview(s)}
    pages.update({f"views/concerns/{slug(c)}.md": concern_page(s, c) for c in CORE_CONCERNS})
    pages.update({f"views/profiles/{p}.md": profile_page(s, p) for p in s.profiles})
    return pages


def example_views(tmp):
    pages = {}
    for e in examples():
        for ext, fmt in (("yaml", "text"), ("html", "html")):
            out = Path(tmp) / "view.out"
            args = [f"@example-{e}", "--label-property", "name", "--format", fmt]   # an example is drawn by its names
            code, text = run("view", *args, "--save-to", str(out))
            if code != 0:
                sys.exit(f"gulliver view {' '.join(args)} failed:\n{text}")
            pages[f"examples/{e}/{e}.view.{ext}"] = read(out)
    return pages


def main():
    check = "--check" in sys.argv[1:]
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        pages = {**schema_views(), **example_views(tmp)}
    for path, text in pages.items():
        text = text.replace("\r\n", "\n")
        current = read(path).replace("\r\n", "\n") if Path(path).is_file() else None
        if check:
            if current is None:
                problems.append(f"missing  {path}")
            elif current != text:
                problems.append(f"stale    {path}")
        elif current != text:
            write(path, text)
            print(f"wrote {path}")
    for f in sorted([*(p for p in ROOT.glob("views/**/*") if p.is_file()), *ROOT.glob("examples/*/*.view.*")]):
        rel = f.relative_to(ROOT).as_posix()
        if rel not in pages and f.name != ".DS_Store":
            if check:
                problems.append(f"leftover {rel}")
            else:
                f.unlink()
                print(f"removed {rel}")
    if check:
        for p in problems:
            print(f"FAIL view {p}")
        if problems:
            print("     run: python tools/gen_views.py")
            return 1
        print(f"ok   views: {len(pages)} up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())

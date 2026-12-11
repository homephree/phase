#!/usr/bin/env python3
"""Generates every view: Markdown pages with Mermaid diagrams, which GitHub draws in place.

Views of the schema are drawn here, not by `gulliver view`, because a PHASe link is an owned reference and Gulliver's schema
view draws only relationship types:

  views/README.md                    the overview: the concerns and how they connect, one thread through them, and an index
  views/concerns/<concern>.md        one per concern of the core: its classes, every reference in or out, and the profile classes of each kind
  views/profiles/<profile>.md        one per profile: its classes, what each is a kind of, its values and references

Views of the examples are drawn from each model and from the questions in its test file:

  examples/README.md                 the one story the examples tell, how they build on each other, and the questions that cross them
  examples/<name>/README.md          one per example: its picture, the questions it answers with their answers, and its elements

    python tools/gen_views.py           write them
    python tools/gen_views.py --check   write nothing; fail if any is missing, stale or left over
"""
import csv
import io
import re
import sys
from pathlib import Path

from common import CORE_CONCERNS, ROOT, examples, profiles, read, run, write

ANY = "Any element"
MIXINS = ["phase-abstraction", "phase-actual", "phase-time"]

# One question that crosses six concerns, drawn on the overview. Each step is checked against the schema, and the core
# example's test `the-executive-thread` asks it of a model.
THREAD = [("Objective", "addresses", "Need"), ("Strategy", "achieves", "Objective"), ("Programme", "delivers", "Strategy"),
          ("Programme", "hasOption", "Option"), ("Programme", "hasProject", "Project"), ("Project", "introduces", "System"),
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
    return table(target, sparql, own)[1]


def table(target, sparql, own=False):
    """The answer to a query: (column names, rows as dicts)."""
    code, out = run("query", target, *(["--own"] if own else []), "--sparql", " ".join(sparql.split()), "--format", "csv")
    if code != 0:
        sys.exit(f"gulliver query {target} failed:\n{out}")
    reader = csv.DictReader(io.StringIO("\n".join(l for l in out.splitlines() if not l.startswith("warning:"))))
    rows = list(reader)
    return reader.fieldnames or [], rows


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
    lines += ["", "## Example", "", f"The [{label.lower()} example](../../examples/{example}/README.md) uses every class, value and reference here, with made-up names, "
              "and answers a question a specialist would ask."]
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
           "which option was chosen, which system is introduced, and who answers for it. Each arrow is a reference in the core, and the kind above each class is its concern. "
           "The [core example](../examples/core/README.md) answers it.", "", thread, "",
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
    out += ["", "## Examples", "", "The [examples](../examples/README.md) tell one made-up story: the [core example](../examples/core/README.md) as the executive sees it, "
            "and one example per profile that builds on it. Each has a page with its picture and the questions it answers."]
    return "\n".join(out) + "\n"


# ---- Writing and checking

def schema_views(s):
    pages = {"views/README.md": overview(s)}
    pages.update({f"views/concerns/{slug(c)}.md": concern_page(s, c) for c in CORE_CONCERNS})
    pages.update({f"views/profiles/{p}.md": profile_page(s, p) for p in s.profiles})
    return pages


# ---- Examples

WHOLE = "brackenshire"   # examples/brackenshire.model.yaml: every example read together
MOST_BOXES = 20          # more than this, and an example's picture is drawn in parts
EXAMPLE_HOW_TO_READ = ("**How to read it.** A box is an element: its class in guillemets, then its name. An arrow is a reference, owned by the element at its "
                       "tail; its label is the name used in the model.")


def model_base():
    """The start of every model element's IRI, from `namespace_base` in gulliver.yaml."""
    return re.search(r'^namespace_base:\s*"([^"]+)"', read("gulliver.yaml"), re.M).group(1) + "/model/example-"


class ModelFile:
    """What is read from an example's YAML as text: its header comment, what it imports, and the order things are written in.
    The examples are written in one regular shape, so this needs no YAML parser (the tools use the standard library only)."""

    def __init__(self, name):
        self.name = name
        self.path = f"examples/{name}.model.yaml" if name == WHOLE else f"examples/{name}/{name}.model.yaml"
        self.tests = self.path.replace(".model.yaml", ".test.yaml")
        self.text = read(self.path)
        self.intro = []
        for line in self.text.splitlines():
            if not line.startswith("#"):
                break
            self.intro.append(line[1:].strip())
        self.imports = re.findall(r"^  - [\w-]+:@example-([\w-]+)$", self.text, re.M)
        self.blocks = {m.group(1): (m.start(), m.group(2)) for m in re.finditer(r"^  - id: (\S+)\n((?:    .*\n?)*)", self.text, re.M)}

    def position(self, ident, prop=None):
        start, block = self.blocks.get(ident, (len(self.text), ""))
        if prop is None:
            return start
        m = re.search(r"\b" + re.escape(prop) + r":", block)
        return m.start() if m else len(block)


class Example:
    """An example as Gulliver reads it: its own elements and those of the examples it imports."""

    def __init__(self, name, files):
        self.name, self.file, self.files = name, files[name], files
        base, target = model_base(), f"@example-{name}"
        things = {}

        def thing(iri):
            example, ident = iri[len(base):].split("#", 1)
            return things.setdefault(iri, {"iri": iri, "id": ident, "example": example, "types": [], "name": None, "values": {}, "refs": [], "source": None, "target": None})

        for r in table(target, f'SELECT ?e ?type WHERE {{ ?e a ?type . FILTER (STRSTARTS(STR(?e), "{base}")) }}')[1]:
            thing(r["e"])["types"].append(local(r["type"]))
        for r in table(target, f'SELECT ?s ?p ?o ?iri WHERE {{ ?s ?p ?o . FILTER (STRSTARTS(STR(?s), "{base}")) FILTER (?p != rdf:type) BIND(isIRI(?o) AS ?iri) }}')[1]:
            t, prop = thing(r["s"]), local(r["p"])
            if r["iri"] == "true" and "/gulliver#" in r["p"]:
                t[prop] = r["o"]            # a relationship's source or target
            elif r["iri"] == "true":
                t["refs"].append((prop, r["o"]))
            elif prop == "name":
                t["name"] = r["o"]
            else:
                t["values"].setdefault(prop, []).append(r["o"])
        order = lambda t: (0 if t["example"] == name else 1 + ([*self.file.imports, t["example"]].index(t["example"])), files[t["example"]].position(t["id"]))
        self.things = {t["iri"]: t for t in sorted(things.values(), key=order)}
        for t in self.things.values():
            f = files[t["example"]]
            t["types"].sort()
            t["values"] = {k: sorted(t["values"][k]) for k in sorted(t["values"], key=lambda k: (f.position(t["id"], k), k))}
            t["refs"].sort(key=lambda r: (f.position(t["id"], r[0]), order(self.things[r[1]])))
        self.elements = [t for t in self.things.values() if t["source"] is None]
        self.relationships = [t for t in self.things.values() if t["source"] is not None]
        self.own = [t for t in self.elements if t["example"] == name]

    def edges(self, keep):
        """References and relationships as (from, label, to), for those `keep` accepts."""
        out = [(t["iri"], prop, o) for t in self.elements for prop, o in t["refs"] if keep(t, self.things[o])]
        out += [(r["source"], f"«relationship» {r['types'][0]}", r["target"]) for r in self.relationships if keep(self.things[r["source"]], self.things[r["target"]])]
        return out


def label_text(text):
    return (text or "").replace('"', "#quot;")


def status(t):
    """An element's status, where it has one, shown under its name: which option is preferred is part of the picture."""
    return "".join(f"<br/><i>{label_text(v)}</i>" for v in t["values"].get("status", []))


def picture(frames, edges, outside=()):
    """frames: [(title or None, [element, ...])]. Elements in `outside` are drawn dashed."""
    ids = {}
    nid = lambda iri: ids.setdefault(iri, f"e{len(ids)}")
    lines = ["```mermaid", "flowchart LR"]
    for i, (title, things) in enumerate(frames):
        pad = "    "
        if title:
            lines.append(f'    subgraph f{i}["{title}"]')
            pad = "        "
        lines += [f'{pad}{nid(t["iri"])}["«{", ".join(t["types"])}»<br/>{label_text(t["name"])}{status(t)}"]' for t in things]
        if title:
            lines.append("    end")
    lines += edge_lines([(nid(a), label, nid(b)) for a, label, b in edges])
    if outside:
        lines.append("    classDef outside stroke-dasharray: 4 3")
        lines.append(f"    class {','.join(nid(t['iri']) for t in outside)} outside")
    return "\n".join(lines + ["```"])


def example_label(s, name):
    return profile_title(f"phase-{name}")[0] if f"phase-{name}" in s.profiles else capital(name)


def class_link(s, cls, up):
    if s.concern_of(cls):
        return f"[`{cls}`]({up}views/concerns/{slug(s.concern_of(cls))}.md)"
    for prof, things in s.profiles.items():
        if cls in things:
            return f"[`{cls}`]({up}views/profiles/{prof}.md)"
    return f"`{cls}`"


def words(variable):
    """A query's column name as a heading: vacantPosts becomes Vacant posts."""
    return capital(re.sub(r"(?<=[a-z])(?=[A-Z])", " ", variable).lower())


def tests_in(path):
    """The tests of a test file as (id, tags, description, query). Read as text: see ModelFile."""
    out = []
    for block in re.split(r"\n  - id: ", read(path).split("\ntests:", 1)[1])[1:]:
        tags = re.search(r"\n    tags: \[(.*?)\]", block)
        description = re.search(r'\n    description: "(.*)"', block)
        q = re.search(r"\n    query: \|\n((?:      .*\n?)+)", block)
        out.append((block.split("\n", 1)[0].strip(), [x.strip() for x in tags.group(1).split(",")] if tags else [],
                    description.group(1) if description else "", "\n".join(l[6:] for l in q.group(1).splitlines()) if q else ""))
    return out


def questions(name, path, link):
    """The tests tagged `question`, each with the answer the model gives now. The test holds the answer to what is expected."""
    lines = []
    for tid, tags, description, sparql in tests_in(path):
        if "question" not in tags:
            continue
        fields, rows = table(f"@example-{name}", sparql)
        rows.sort(key=lambda r: [r[f] for f in fields])     # a query returns rows in no order: the page must be the same wherever it is made
        lines += [f"**{description}**", "", "| " + " | ".join(words(f) for f in fields) + " |", "|" + "---|" * len(fields)]
        lines += ["| " + " | ".join(cell(r[f]) or "—" for f in fields) + " |" for r in rows]
        lines += ["", f'<details><summary>The query: test <code>{tid}</code> in <a href="{link}">{Path(path).name}</a></summary>', "", "```sparql", sparql, "```", "", "</details>", ""]
    return lines


def element_rows(s, ex, things, up, note=True):
    """Table rows: element, class, values, references."""
    def named(iri):
        t = ex.things[iri]
        return cell(t["name"] or t["id"]) + (f" *({t['example']})*" if note and t["example"] != ex.name else "")
    rows = []
    for t in things:
        values = "<br/>".join(f"`{k}`: {cell(', '.join(v))}" for k, v in t["values"].items())
        refs = "<br/>".join(f"`{prop}` → {named(o)}" for prop, o in t["refs"])
        first = f"{named(t['source'])} → {named(t['target'])}" if t["source"] else cell(t["name"])
        rows.append(f"| {first} | {', '.join(class_link(s, c, up) for c in t['types'])} | {values} | {refs} |")
    return rows


def intro_lines(f):
    return [x for line in f.intro for x in ((f"*{line}*" if line.startswith("Everything here is made up") else line), "")]


def example_page(s, ex):
    name, f, up = ex.name, ex.file, "../../"
    label = example_label(s, name)
    lines = [GENERATED.replace("the schemas", "the model and its tests").replace("change the schema", "change those"), f"# {label} example", ""] + intro_lines(f)
    about = [f"**Model:** [{name}.model.yaml]({name}.model.yaml)", f"**Questions:** [{name}.test.yaml]({name}.test.yaml)"]
    if f"phase-{name}" in s.profiles:
        about.insert(0, f"**Profile:** [{label}]({up}views/profiles/phase-{name}.md)")
    if f.imports:
        about.append("**Builds on:** " + ", ".join(f"[{example_label(s, i).lower()}](../{i}/README.md)" for i in f.imports))
    lines += [" · ".join(about) + " · [all the examples](../README.md)", ""]

    if f.imports:      # a profile's example: its own elements, and those of other examples it points at or says something about
        edges = ex.edges(lambda a, b: name in (a["example"], b["example"]))

        def part(part_edges, all_own):
            touched = {i for a, _, b in part_edges for i in (a, b)}
            frames = [(f"«Example» {label}", [t for t in ex.own if all_own or t["iri"] in touched])]
            frames += [(f"«Example» {example_label(s, i)}", [t for t in ex.elements if t["example"] == i and t["iri"] in touched]) for i in f.imports]
            return picture([fr for fr in frames if fr[1]], part_edges, [t for _, things in frames[1:] for t in things])

        how = EXAMPLE_HOW_TO_READ + " A frame holds the elements of one example; a box with a dashed border is an element of an example this one builds on."
        boxes = len({i for a, _, b in edges for i in (a, b)} | {t["iri"] for t in ex.own})
        hubs = [t for t in ex.own if len({b for a, _, b in edges if a == t["iri"]}) >= 3]
        if boxes <= MOST_BOXES or not hubs:
            lines += ["## The picture", "", part(edges, True), "", how, ""]
        else:           # too many boxes for one picture: one part for each element that points at three or more others, and one for the rest
            lines += ["## The picture", "", f"There are {boxes} boxes, too many for one picture, so it is drawn in parts: one for each element that points at three or more "
                      "others, then one for the rest.", ""]
            for t in hubs:
                lines += [f"### {t['name']}", "", part([e for e in edges if e[0] == t["iri"]], False), ""]
            rest = [e for e in edges if e[0] not in {t["iri"] for t in hubs}]
            linked = {i for a, _, b in edges for i in (a, b)}
            if rest or any(t["iri"] not in linked for t in ex.own):
                lines += ["### The rest", "", part(rest, False), ""]
            lines += [how, ""]
    else:              # the core example: one thread across the concerns here, then a picture per concern below
        kind = lambda t, cls: any(cls in s.kinds(c) for c in t["types"])
        on_thread = lambda a, prop, b: any(prop == p and kind(a, src) and kind(b, tgt) for src, p, tgt in THREAD)
        edges = [(a, prop, b) for a, prop, b in ex.edges(lambda a, b: True) if on_thread(ex.things[a], prop, ex.things[b])]
        touched = {i for a, _, b in edges for i in (a, b)}
        lines += ["## The thread", "", "One question crosses six concerns: for the need, which objective addresses it, which strategy achieves that, which options there were, "
                  "which system is introduced, and who answers for it. These are the elements that answer it.", "",
                  picture([(None, [t for t in ex.elements if t["iri"] in touched])], edges), "", EXAMPLE_HOW_TO_READ, ""]

    lines += ["## The questions it answers", "", "Each question is a test: the table is the answer the model gives, and the test fails if the answer changes.", ""]
    lines += questions(name, f.tests, f"{name}.test.yaml")
    also = [d for _, tags, d, _ in tests_in(f.tests) if "question" not in tags and d]
    lines += ["The example is also held to the tests every model must pass and to using every class and property it is the example of "
              f"([tests/model/]({up}tests/model/))." + "".join(f" And: {d}" for d in also), ""]

    if f.imports:
        lines += ["## Its elements", "", "| Element | Class | Values | References |", "|---|---|---|---|"] + element_rows(s, ex, ex.own, up)
        if any(r["example"] == name for r in ex.relationships):
            lines += ["", "## Its relationships", "", "A link is written as a relationship, not a reference, only when it has values or references of its own.", "",
                      "| From → to | Relationship | Values | References |", "|---|---|---|---|"]
            lines += element_rows(s, ex, [r for r in ex.relationships if r["example"] == name], up)
        added = [(t, prop, o) for t in ex.elements if t["example"] != name for prop, o in t["refs"] if ex.things[o]["example"] == name]
        if added:
            lines += ["", "## What it adds to other examples' elements", "", "A fact about an element of another example, written here as a link.", "",
                      "| Element | Reference | Element here |", "|---|---|---|"]
            lines += [f"| {cell(t['name'])} *({t['example']})* | `{prop}` | {cell(ex.things[o]['name'])} |" for t, prop, o in added]
    else:
        lines += ["## The story, concern by concern", ""]
        concern = lambda t: s.concern_of(t["types"][0])
        for c in CORE_CONCERNS:
            own = [t for t in ex.elements if concern(t) == c]
            edges = ex.edges(lambda a, b: c in (concern(a), concern(b)))
            touched = {i for a, _, b in edges for i in (a, b)}
            shown = [t for t in ex.elements if t in own or t["iri"] in touched]
            frames = [(f"«Concern» {k}", [t for t in shown if concern(t) == k]) for k in [c] + [k for k in CORE_CONCERNS if k != c]]
            lines += [f"### {c}", "", f"{capital(s.about[c])} ([the classes]({up}views/concerns/{slug(c)}.md))", "",
                      picture([fr for fr in frames if fr[1]], edges, [t for t in shown if t not in own]), "",
                      "| Element | Class | Values | References |", "|---|---|---|---|"] + element_rows(s, ex, own, up) + [""]
        lines += ["A box with a dashed border is an element of another concern."]
    return "\n".join(lines).rstrip() + "\n"


def examples_index(s, files, pages_of):
    whole = files[WHOLE]
    lines = [GENERATED.replace("the schemas", "the models and their tests").replace("change the schema", "change those"), "# The examples: one made-up story", "",
             "Brackenshire is a made-up county. It wants people with a joint problem seen quickly, and it has too few physiotherapists. Its joint care programme lets "
             "people refer themselves to physiotherapy through an online triage, which it buys instead of building.", "",
             "The [core example](core/README.md) tells that story as an executive would, in the core alone. Each profile's example tells the same story as one specialist "
             "sees it: it imports the core example, adds only what that specialist adds, and points at the core's elements where it means the same thing. So the "
             "examples can be read one at a time, or all together.", "",
             "*Everything in them is made up: the places, the bodies, the people and the figures. Any resemblance to a real organisation is coincidence.*", "",
             "## How they build on each other", "", "An arrow reads \"builds on\": the example at its tail imports the one at its head.", ""]
    names = sorted((n for n in files if n != WHOLE), key=lambda n: (n != "core", n))
    lines += ["```mermaid", "flowchart RL"] + [f'    {n.replace("-", "_")}["{example_label(s, n)}"]' for n in names]
    lines += [f'    {n.replace("-", "_")} --> {i.replace("-", "_")}' for n in names for i in files[n].imports] + ["```", ""]
    lines += ["## The examples", "", "| Example | What it shows | Elements of its own | Builds on |", "|---|---|---|---|"]
    for n in names:
        f = files[n]
        builds = ", ".join(example_label(s, i).lower() for i in f.imports) or "nothing: it is the base"
        lines.append(f"| [{example_label(s, n)}]({n}/README.md) | {cell(f.intro[0])} | {pages_of[n]} | {builds} |")
    lines += ["", "Each example's page has its picture, the questions it answers with their answers, and its elements.", "",
              "## Questions that cross the views", "",
              f"[{WHOLE}.model.yaml]({WHOLE}.model.yaml) imports every example and adds nothing, so a question can run from one specialist's view to another's. "
              "Each question is a test: the table is the answer the models give together, and the test fails if the answer changes.", ""]
    lines += questions(WHOLE, whole.tests, f"{WHOLE}.test.yaml")
    lines += ["## How they are kept honest", "",
              "- Every example passes the tests that hold for any model ([tests/model/any-model.test.yaml](../tests/model/any-model.test.yaml)).",
              "- The core example uses every class and property of the core, and each profile's example every class and property of its profile "
              "([tests/model/coverage.test.yaml](../tests/model/coverage.test.yaml)).",
              "- Every question on these pages is a test with its expected answer, beside the model it is asked of.",
              "- The pages are generated by `python tools/gen_views.py`, and CI fails if one is out of date."]
    return "\n".join(lines) + "\n"


def example_views(s):
    files = {n: ModelFile(n) for n in [*examples(), WHOLE]}
    built = {n: Example(n, files) for n in examples()}
    pages = {f"examples/{n}/README.md": example_page(s, ex) for n, ex in built.items()}
    pages["examples/README.md"] = examples_index(s, files, {n: len(ex.own) + sum(r["example"] == n for r in ex.relationships) for n, ex in built.items()})
    return pages


def main():
    check = "--check" in sys.argv[1:]
    problems = []
    s = Schemas()
    pages = {**schema_views(s), **example_views(s)}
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
    for f in sorted([*(p for p in ROOT.glob("views/**/*") if p.is_file()), *ROOT.glob("examples/**/*.view.*"), *ROOT.glob("examples/**/README.md")]):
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

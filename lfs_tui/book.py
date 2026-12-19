from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree as ET
import re


@dataclass
class Command:
    text: str
    is_chroot: bool = True


@dataclass
class Step:
    id: str
    chapter: str
    title: str
    commands: list[Command] = field(default_factory=list)
    explanation: str = ""


def _is_host(title: str) -> bool:
    t = title.lower()
    return any(k in t for k in (
        "partition", "mounting", "mount ", "creating a file system",
        "setting the", "host", "preparing", "environment",
        "downloading", "packages", "final preparations",
    ))


def _load_entities(book_dir: Path) -> dict[str, str]:
    ents: dict[str, str] = {}
    if not book_dir.exists():
        return ents
    for f in book_dir.rglob("*.ent"):
        try:
            text = f.read_text(errors="ignore")
        except OSError:
            continue
        for m in re.finditer(r'<!ENTITY\s+(\S+)\s+"([^"]*)"', text):
            ents[m.group(1)] = m.group(2)
    return ents


def _replace_entities(text: str, ents: dict[str, str]) -> str:
    def repl(m):
        name = m.group(1)
        return ents.get(name, m.group(0))
    return re.sub(r"&([A-Za-z_][\w.-]*);", repl, text)


def _strip_doctype(raw: str) -> str:
    """Remove <!DOCTYPE ...> including internal [...] subset."""
    out: list[str] = []
    i, n = 0, len(raw)
    while i < n:
        if raw.startswith("<!DOCTYPE", i):
            j, depth = i, 0
            while j < n:
                if raw[j] == "[":
                    depth += 1
                elif raw[j] == "]":
                    depth -= 1
                elif raw[j] == ">" and depth == 0:
                    j += 1
                    break
                j += 1
            i = j
        else:
            out.append(raw[i])
            i += 1
    return "".join(out)


def _chapter_files(path: Path) -> list[Path]:
    if path.is_dir():
        return sorted(path.glob("chapter*/*.xml"))
    return [path]


def _parse_one(xml_file: Path, ents: dict[str, str]) -> list[Step]:
    raw = xml_file.read_text(errors="ignore")
    raw = _strip_doctype(_replace_entities(raw, ents))
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return []

    steps: list[Step] = []
    for sect in root.iter():
        if sect.tag not in ("sect1", "sect2"):
            continue
        sid = sect.get("id") or ""
        title = (sect.findtext("title") or "").strip()
        if not sid or not title:
            continue
        screens = [s for s in sect.iter("screen")
                   if s.text and s.text.strip()]
        if not screens:
            continue
        host = _is_host(title)
        cmds = [Command(text=s.text.strip(), is_chroot=not host)
                for s in screens]
        paras = [p.text.strip() for p in sect.iter("para")
                 if p.text and p.text.strip()]
        steps.append(Step(
            id=sid,
            chapter=xml_file.parent.name,
            title=title,
            commands=cmds,
            explanation="\n".join(paras[:3]),
        ))
    return steps


def parse_book(path: str) -> list[Step]:
    p = Path(path)
    ents = _load_entities(p if p.is_dir() else p.parent)
    steps: list[Step] = []
    for f in _chapter_files(p):
        steps.extend(_parse_one(f, ents))
    return steps

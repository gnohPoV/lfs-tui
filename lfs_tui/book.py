from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree as ET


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


def _chapter_files(path: Path) -> list[Path]:
    if path.is_dir():
        return sorted(path.glob("chapter*/*.xml"))
    return [path]


def _parse_one(xml_file: Path) -> list[Step]:
    tree = ET.parse(xml_file)
    root = tree.getroot()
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
    steps: list[Step] = []
    for f in _chapter_files(p):
        try:
            steps.extend(_parse_one(f))
        except ET.ParseError:
            continue
    return steps

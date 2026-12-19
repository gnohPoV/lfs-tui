from dataclasses import dataclass, field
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

def parse_book(xml_path: str) -> list[Step]:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    steps: list[Step] = []

    for ch in root.iter("chapter"):
        ch_title = (ch.findtext("title") or "").strip()
        for sect in ch.iter():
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
                    for s in screens if s.text.strip()]

            paras = [p.text.strip() for p in sect.iter("para")
                     if p.text and p.text.strip()]
            explanation = "\n".join(paras[:3])

            steps.append(Step(id=sid, chapter=ch_title, title=title,
                              commands=cmds, explanation=explanation))
    return steps
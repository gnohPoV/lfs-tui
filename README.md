# 🐧 LFS TUI

[🇬🇧 English](README.md) | [🇻🇳 Tiếng Việt](README.vi.md)

A terminal UI installer and step-runner for **Linux From Scratch** (LFS). It walks the book chapter by chapter, runs commands in order, streams output, and remembers where you stopped.

> ⚠️ Early development — parser and chroot handling will need tuning for your book version.

## ✨ Features

- 📖 **Reads real LFS book XML** — parses chapters/sections from DocBook source.
- 🖥️ **Two execution contexts** — host commands (`mount`, `parted`) run on host; build commands run in `chroot`.
- 💾 **Resumable state** — `lfs.state.json` written after each completed step. Quit anytime, resume later.
- 📜 **Live output** — stdout/stderr stream into log pane while a step runs.
- ⛔ **Stop runaway build** — `esc` kills the running subprocess.
- ⏭️ **Next unfinished step** — `n` jumps to the next incomplete step.

## 🧱 Why a TUI

Chapter 5–6 of the book is the wall: the cross-toolchain, built as non-root `lfs` user with exact flags. This tool keeps you on the path — shows what to run, runs it, remembers it's done.

## 📋 Requirements

- 🐧 **Linux host** (Gentoo LiveGUI, Ubuntu live, Arch, etc.) — `chroot` and `mount` are Linux-only.
- 🐍 **Python 3.11+**
- 📚 **LFS book source** (DocBook XML).

🪟 Windows is supported only for editing and testing the parser; a real build needs a Linux host.

## 📦 Installation

```bash
git clone https://github.com/gnohPoV/lfs-tui.git
cd lfs-tui
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```
Get the LFS book:

```bash
git clone https://git.linuxfromscratch.org/lfs.git ~/lfs-book
```
If the repo only contains raw XML, render it first (needs xsltproc + docbook-xsl):

```bash
sudo apt install xsltproc docbook-xsl
cd ~/lfs-book && make
```

## 🚀 Usage
```bash
sudo .venv/bin/lfs-tui \
  --root /mnt/lfs \
  --book ~/lfs-book/book/book/index.xml
```
Pick the interface language via env var or --lang:

```bash
LFS_TUI_LANG=vi sudo .venv/bin/lfs-tui --root /mnt/lfs --book ~/lfs-book/book/book/index.xml
```
or
```bash
sudo .venv/bin/lfs-tui --root /mnt/lfs --book ~/lfs-book/book/book/index.xml --lang vi
```
Default: en. Supported: en, vi.

## 🧰 One-time host prep
Host prep the tool does not do for you (see book chapters 2–4):

```bash
export LFS=/mnt/lfs
sudo mkdir -pv $LFS/{etc,var,tools,sources,usr/{bin,lib,sbin},dev,proc,sys,run,tmp}
sudo chmod 1777 $LFS/tmp
sudo groupadd -f lfs
sudo useradd -s /bin/bash -g lfs -m -k /dev/null lfs
sudo chown -v lfs $LFS/{usr,var,etc,tools,sources}
sudo chown -v lfs $LFS
```
Download source tarballs into $LFS/sources using the book's wget-list-systemd.

## ⌨️ Keys

| Key | Action |
|---|---|
| `↑` / `↓` | Walk the step list |
| `r` | Run the highlighted step |
| `n` | Jump to the next unfinished step |
| `esc` | Kill the running command |
| `q` | Quit (state saved) |

## 🌐 Language
The TUI picks its interface language from LFS_TUI_LANG or the --lang flag:

```bash
LFS_TUI_LANG=vi sudo .venv/bin/lfs-tui --root /mnt/lfs --book ~/lfs-book/book/book/index.xml
```
Default: en. Supported: en, vi.

## 🗂️ Project layout
```text
lfs-tui/
├── pyproject.toml
└── lfs_tui/
    ├── __init__.py
    ├── app.py        # Textual app, panes, keybinds
    ├── book.py       # DocBook XML → Step objects
    ├── chroot.py     # mount / run / kill inside chroot
    ├── runner.py     # execute a Step command by command
    ├── state.py      # resumable lfs.state.json
    └── i18n.py       # en / vi strings
```

## ⚠️ Known limits
🚫 No shell escape yet — a real PTY inside the TUI is not wired up. Alt-tab to a terminal to poke around in the chroot.

📥 No package download — fetch sources with the book's wget-list-systemd before starting.

⚙️ No menuconfig helper — kernel configuration is yours to make.

🔧 Parser is heuristic — if steps look wrong, tweak the tag walk in book.py.

## 📄 License

MIT

# 🐧 LFS TUI

[🇬🇧 English](README.md) | [🇻🇳 Tiếng Việt](README.vi.md)

Trình cài đặt và chạy từng bước bằng giao diện terminal cho **Linux From Scratch** (LFS). Nó dẫn bạn qua từng chương của sách, chạy lệnh theo đúng thứ tự, hiển thị output trực tiếp và nhớ chỗ bạn đã dừng.

> ⚠️ Đang phát triển — parser và cách xử lý chroot sẽ cần tinh chỉnh theo phiên bản sách của bạn.

## ✨ Tính năng

- 📖 **Đọc XML gốc của sách LFS** — phân tích chương và mục trực tiếp từ mã nguồn DocBook.
- 🖥️ **Hai ngữ cảnh thực thi** — lệnh host (`mount`, `parted`) chạy trên host; lệnh build chạy trong `chroot`.
- 💾 **Lưu trạng thái, chạy tiếp được** — `lfs.state.json` được ghi sau mỗi bước hoàn thành. Thoát lúc nào cũng được, mở lại là chạy tiếp.
- 📜 **Output trực tiếp** — stdout/stderr đổ thẳng vào khung log khi bước đang chạy.
- ⛔ **Dừng tiến trình đang chạy** — `esc` kết thúc subprocess hiện tại.
- ⏭️ **Tới bước chưa xong kế tiếp** — `n` nhảy thẳng tới bước kế tiếp chưa hoàn thành.

## 🧱 Vì sao cần TUI

Chương 5–6 của sách là bức tường thật sự: cross-toolchain, build bằng user `lfs` không phải root, với cờ chính xác từng lệnh. Công cụ này giữ bạn trên đúng đường — cho biết cần chạy gì, chạy nó, và nhớ là đã xong.

## 📋 Yêu cầu

- 🐧 **Host Linux** (Gentoo LiveGUI, Ubuntu live, Arch, v.v.) — `chroot` và `mount` chỉ chạy trên Linux.
- 🐍 **Python 3.11+**
- 📚 **Mã nguồn sách LFS** (DocBook XML).

🪟 Windows chỉ dùng để sửa code và thử parser; build thật cần host Linux.

## 📦 Cài đặt

```bash
git clone https://github.com/gnohPoV/lfs-tui.git
cd lfs-tui
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```
Lấy sách LFS:

```bash
git clone https://git.linuxfromscratch.org/lfs.git ~/lfs-book
```

Nếu repo chỉ có XML thô, render trước (cần xsltproc + docbook-xsl):

```bash
sudo apt install xsltproc docbook-xsl
cd ~/lfs-book && make
```

## 🚀 Cách dùng
```bash
sudo .venv/bin/lfs-tui \
  --root /mnt/lfs \
  --book ~/lfs-book/book/book/index.xml
```
Chọn ngôn ngữ giao diện qua biến môi trường hoặc --lang:

```bash
LFS_TUI_LANG=vi sudo .venv/bin/lfs-tui --root /mnt/lfs --book ~/lfs-book/book/book/index.xml
# hoặc
sudo .venv/bin/lfs-tui --root /mnt/lfs --book ~/lfs-book/book/book/index.xml --lang vi
```
Mặc định: en. Hỗ trợ: en, vi.

## 🧰 Chuẩn bị host (một lần)
Phần chuẩn bị host làm một lần mà công cụ không tự làm (xem sách, chương 2–4):

```bash
export LFS=/mnt/lfs
sudo mkdir -pv $LFS/{etc,var,tools,sources,usr/{bin,lib,sbin},dev,proc,sys,run,tmp}
sudo chmod 1777 $LFS/tmp
sudo groupadd -f lfs
sudo useradd -s /bin/bash -g lfs -m -k /dev/null lfs
sudo chown -v lfs $LFS/{usr,var,etc,tools,sources}
sudo chown -v lfs $LFS
```
Tải các gói nguồn vào $LFS/sources bằng wget-list-systemd của sách.

## ⌨️ Phím tắt

| Phím | Tác dụng |
|---|---|
| `↑` / `↓` | Di chuyển trong danh sách bước |
| `r` | Chạy bước đang chọn |
| `n` | Nhảy tới bước chưa xong kế tiếp |
| `esc` | Dừng lệnh đang chạy |
| `q` | Thoát (trạng thái đã được lưu) |

## 🌐 Ngôn ngữ
TUI chọn ngôn ngữ giao diện theo biến LFS_TUI_LANG hoặc cờ --lang:

```bash
LFS_TUI_LANG=vi sudo .venv/bin/lfs-tui --root /mnt/lfs --book ~/lfs-book/book/book/index.xml
```
Mặc định: en. Hỗ trợ: en, vi.

## 🗂️ Cấu trúc dự án
```text
lfs-tui/
├── pyproject.toml
└── lfs_tui/
    ├── __init__.py
    ├── app.py        # Textual app, khung, phím tắt
    ├── book.py       # DocBook XML → Step objects
    ├── chroot.py     # mount / run / kill trong chroot
    ├── runner.py     # chạy từng lệnh của một Step
    ├── state.py      # lfs.state.json để chạy tiếp
    └── i18n.py       # chuỗi en / vi
```

## ⚠️ Giới hạn đã biết

🚫 Chưa có shell escape — chưa nối PTY thật vào TUI. Cần gõ lệnh trong chroot thì alt-tab sang terminal.

📥 Chưa tự tải gói — tải nguồn bằng wget-list-systemd của sách trước khi bắt đầu.

⚙️ Chưa hỗ trợ menuconfig — cấu hình kernel là việc của bạn.

🔧 Parser còn heuristic — nếu danh sách bước sai, chỉnh phần duyệt tag trong book.py.

## 📄 Giấy phép

MIT

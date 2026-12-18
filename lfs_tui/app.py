from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Static, RichLog, ListView, ListItem, Label
from textual.binding import Binding

from .book import parse_book, Step
from .chroot import Chroot
from .runner import run_step
from .state import load, mark_done


class StepItem(ListItem):
    def __init__(self, step: Step, done: bool):
        self.step = step
        mark = "✓" if done else "·"
        super().__init__(Label(f"{mark} {step.title}"))


class LfsApp(App):
    CSS = """
    Screen { layout: horizontal; }
    #left  { width: 34%; border: solid $accent; }
    #right { width: 66%; }
    #head  { height: 16%; border: solid $accent; padding: 0 1; }
    #cmd   { height: 28%; border: solid $accent; padding: 0 1; }
    #log   { height: 56%; border: solid $accent; }
    """
    BINDINGS = [
        Binding("q", "quit", "quit"),
        Binding("r", "run_selected", "run"),
        Binding("n", "next_undone", "next"),
        Binding("f", "filter", "filter"),
        Binding("escape", "interrupt", "stop"),
    ]

    def __init__(self, root: str, book_xml: str):
        super().__init__()
        self.chroot = Chroot(root)
        self.all_steps = parse_book(book_xml)
        self.steps = list(self.all_steps)
        self.state = load()
        self.running = False

    def compose(self) -> ComposeResult:
        with Horizontal():
            with Vertical(id="left"):
                yield Static(f"{len(self.steps)} steps", id="count")
                yield ListView(
                    *[StepItem(s, s.id in self.state["done"]) for s in self.steps],
                    id="steps",
                )
            with Vertical(id="right"):
                yield Static("select a step", id="head")
                yield Static("", id="cmd")
                yield RichLog(id="log", markup=True)

    def _refresh_list(self):
        lv = self.query_one("#steps", ListView)
        lv.clear()
        for s in self.steps:
            lv.append(StepItem(s, s.id in self.state["done"]))
        self.query_one("#count", Static).update(
            f"{sum(1 for s in self.all_steps if s.id in self.state['done'])}"
            f"/{len(self.all_steps)} done"
        )

    def on_list_view_highlighted(self, event):
        step = event.item.step
        self.query_one("#head", Static).update(
            f"[bold]{step.chapter}[/]\n{step.title}\n{step.explanation[:260]}"
        )
        self.query_one("#cmd", Static).update(
            "\n".join(
                f"$ ({'chroot' if c.is_chroot else 'host'}) {c.text}"
                for c in step.commands
            )
        )

    def action_run_selected(self):
        if self.running:
            return
        lv = self.query_one("#steps", ListView)
        if not lv.highlighted_child:
            return
        step = lv.highlighted_child.step
        log = self.query_one("#log", RichLog)
        log.write(f"[bold]{step.title}[/]\n")
        self.running = True
        try:
            ok = run_step(
                self.chroot, step,
                on_line=lambda t: self.call_from_thread(log.write, t.rstrip()),
                on_done=lambda sid: self.call_from_thread(self._done, sid),
            )
            if not ok:
                log.write("[red]stopped[/]\n")
        finally:
            self.running = False

    def _done(self, sid: str):
        mark_done(self.state, sid)
        self._refresh_list()

    def action_next_undone(self):
        for i, s in enumerate(self.steps):
            if s.id not in self.state["done"]:
                self.query_one("#steps", ListView).index = i
                break

    def action_filter(self):
        self.query_one("#log", RichLog).write("(filter stub — type in future)\n")

    def action_interrupt(self):
        if self.running:
            self.chroot.kill()
            self.running = False
            self.query_one("#log", RichLog).write("[yellow]killed[/]\n")


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--root", default="/mnt/lfs")
    p.add_argument("--book", required=True)
    args = p.parse_args()
    with Chroot(args.root):
        LfsApp(args.root, args.book).run()


if __name__ == "__main__":
    main()
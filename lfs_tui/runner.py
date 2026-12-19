from .chroot import Chroot
from .book import Step

def run_step(chroot: Chroot, step: Step, on_line, on_done) -> bool:
    total = len(step.commands)
    for i, cmd in enumerate(step.commands, 1):
        tag = "chroot" if cmd.is_chroot else "host"
        on_line(f"\n$ [{i}/{total}] ({tag}) {cmd.text}\n")
        rc = chroot.run(cmd.text, in_chroot=cmd.is_chroot, stream=on_line)
        if rc != 0:
            on_line(f"\n!! exit {rc} — stopping\n")
            return False
    on_done(step.id)
    return True
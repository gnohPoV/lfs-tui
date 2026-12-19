import os, subprocess

class Chroot:
    def __init__(self, root: str):
        self.root = os.path.abspath(root)
        self.mounted = False
        self._proc: subprocess.Popen | None = None

    def mount(self) -> None:
        if self.mounted:
            return
        for src, dst, fstype in [
            ("proc", f"{self.root}/proc", "proc"),
            ("sysfs", f"{self.root}/sys", "sysfs"),
            ("devtmpfs", f"{self.root}/dev", "devtmpfs"),
        ]:
            if os.path.exists(dst):
                subprocess.run(["mount", "-t", fstype, src, dst],
                               check=False, capture_output=True)
        self.mounted = True

    def umount(self) -> None:
        for d in ("dev", "sys", "proc"):
            subprocess.run(["umount", f"{self.root}/{d}"],
                           check=False, capture_output=True)
        self.mounted = False

    def run(self, cmd: str, in_chroot: bool = True, stream=None) -> int:
        argv = (["chroot", self.root, "/bin/bash", "-c", cmd]
                if in_chroot else ["bash", "-c", cmd])
        self._proc = subprocess.Popen(
            argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, bufsize=1, env={**os.environ, "LFS": self.root},
        )
        for line in self._proc.stdout:
            if stream:
                stream(line)
        rc = self._proc.wait()
        self._proc = None
        return rc

    def kill(self) -> None:
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self._proc.kill()

    def __enter__(self):
        self.mount(); return self

    def __exit__(self, *a):
        self.umount()
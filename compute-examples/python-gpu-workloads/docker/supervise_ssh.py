"""Stop the persistent container if either setup or its inherited sshd exits."""

import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def stop_workload(workload, signum):
    deadline = time.monotonic() + 5
    try:
        os.killpg(workload.pid, signum)
        # The shell can exit before its descendants finish their cleanup.
        while time.monotonic() < deadline:
            workload.poll()
            os.killpg(workload.pid, 0)
            time.sleep(0.1)
        os.killpg(workload.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    workload.wait()


def main(script):
    # The base starts sshd and execs CMD. The daemon is our child, but isn't
    # in Bash's job table. waitpid detects its exit without polling or PID reuse.
    try:
        sshd = int((Path(os.environ["XDG_RUNTIME_DIR"]) / "sshd.pid").read_text())
        if sshd <= 0 or os.waitpid(sshd, os.WNOHANG)[0]:
            return "Requested sshd is not running"
    except (KeyError, OSError, ValueError):
        return "Requested sshd did not start"

    watched = {signal.SIGCHLD, signal.SIGTERM, signal.SIGINT}
    original_mask = signal.pthread_sigmask(signal.SIG_BLOCK, watched)
    # Block before spawning so a fast exit or stop cannot race the first wait.
    # Only the single-threaded supervisor uses sigwait; restore the child's mask.
    workload = subprocess.Popen(["bash", script, "--supervised"], start_new_session=True,
                                preexec_fn=lambda: signal.pthread_sigmask(signal.SIG_SETMASK, original_mask))
    while True:
        if os.waitpid(sshd, os.WNOHANG)[0]:
            stop_workload(workload, signal.SIGTERM)
            return "sshd exited; stopping the persistent workload"
        if workload.poll() is not None:
            return workload.returncode or "Persistent workload exited unexpectedly"
        signum = signal.sigwait(watched)
        if signum in (signal.SIGTERM, signal.SIGINT):
            stop_workload(workload, signum)
            return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

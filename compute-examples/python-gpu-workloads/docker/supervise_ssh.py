"""Stop the persistent container if either setup or its inherited sshd exits."""

import os
from pathlib import Path
import signal
import subprocess
import sys


def main(script):
    # The base starts sshd and execs CMD. The daemon is our child, but isn't
    # in Bash's job table. waitpid detects its exit without polling or PID reuse.
    try:
        sshd = int((Path(os.environ["XDG_RUNTIME_DIR"]) / "sshd.pid").read_text())
        if sshd <= 0 or os.waitpid(sshd, os.WNOHANG)[0]:
            return "Requested sshd is not running"
    except (OSError, ValueError):
        return "Requested sshd did not start"

    workload = subprocess.Popen(["bash", script, "--supervised"], start_new_session=True)
    while True:
        pid, status = os.wait()
        if pid == sshd:
            try:
                os.killpg(workload.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            workload.wait()
            return "sshd exited; stopping the persistent workload"
        if pid == workload.pid:
            workload.returncode = os.waitstatus_to_exitcode(status)
            return workload.returncode or "Persistent workload exited unexpectedly"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

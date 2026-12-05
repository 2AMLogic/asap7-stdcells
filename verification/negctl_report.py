"""Per-case reporting shared by the negative-control drivers.

design/check_gds_fresh_negctl.py, design/check_cdl_fresh_negctl.py and
verification/check_tier_floor_negctl.py each keep their own fixtures, checker
arguments and expectations and compute every verdict themselves; this module
only prints what a verdict came to:

  ok  : <label> (exit N, expected token '<token>')
  FAIL: <label> (exit N, expected token '<token>')
        stdout: <last 200 characters of the checker's stdout>
        stderr: <last 200 characters of the checker's stderr>

A miss never stops the loop: the remaining cases still run, and `summary()`
prints `negative control: <n> case(s) FAILED` and returns 1, where a run with
no miss prints `every broken copy was flagged` and returns 0. A driver that
stopped at the first miss, or exited 0 on one, would read as a pass.

This module is stdlib-only so design/ and verification/ can share it; a
driver that itself runs under -I puts this directory on sys.path first (-I
does not add the script dir).
"""

TAIL = 200


class Reporter:
    """One line per case, the stream tails on a miss, and the final summary."""

    def __init__(self):
        self.failed = 0

    def case(self, label, proc, token, ok):
        """Report one case: `proc` ran the checker and `ok` is the caller's verdict."""
        print("%s: %s (exit %d, expected token %r)"
              % ("ok  " if ok else "FAIL", label, proc.returncode, token))
        if not ok:
            self.failed += 1
            print("      stdout: %s" % proc.stdout.strip()[-TAIL:])
            print("      stderr: %s" % proc.stderr.strip()[-TAIL:])

    def summary(self):
        """Print the final line; return the driver's exit status, 1 when any case missed."""
        print("negative control: %s" % ("every broken copy was flagged" if not self.failed
                                        else "%d case(s) FAILED" % self.failed))
        return 1 if self.failed else 0

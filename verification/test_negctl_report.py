"""Self-test for the reporter the GDS, CDL and tier-floor negative controls
share (stdlib only; no klt, no PDK).

    python3 -I verification/test_negctl_report.py
    All self-tests at once: python3 verification/run_selftests.py

The forced failure is the point: a case whose expected token cannot match
must be reported with the tail of each output stream, must not stop the
remaining cases, and must end in exit status 1 -- a negative control that
exits 0 on a miss, or stops at the first one, reads as a pass. It is driven
through the real tier-floor driver, whose cases() is replaced for one run.
"""
import contextlib
import io
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_tier_floor_negctl as tier_floor  # noqa: E402
import negctl_report  # noqa: E402


def ran(code, out="", err=""):
    """Stands in for a finished checker run."""
    return SimpleNamespace(returncode=code, stdout=out, stderr=err)


class ReporterFormat(unittest.TestCase):
    def report(self, *cases):
        """Run `cases` through a fresh Reporter: its exit status and what it printed."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rep = negctl_report.Reporter()
            for case in cases:
                rep.case(*case)
            rc = rep.summary()
        return rc, out.getvalue()

    def test_a_passing_case_prints_one_line_and_exits_0(self):
        rc, text = self.report(("unmodified", ran(0, "fresh: INVx1\n"), "fresh:", True))
        self.assertEqual(text, "ok  : unmodified (exit 0, expected token 'fresh:')\n"
                               "negative control: every broken copy was flagged\n")
        self.assertEqual(rc, 0)

    def test_a_miss_prints_the_last_200_of_each_stream_and_exits_1(self):
        rc, text = self.report(("record file deleted", ran(1, "0123456789" * 30, "boom\n"),
                                "MALFORMED", False))
        self.assertEqual(text, "FAIL: record file deleted (exit 1, expected token 'MALFORMED')\n"
                               "      stdout: " + "0123456789" * 20 + "\n"
                               "      stderr: boom\n"
                               "negative control: 1 case(s) FAILED\n")
        self.assertEqual(rc, 1)

    def test_every_miss_is_counted(self):
        rc, text = self.report(("first", ran(0), "absent", False),
                               ("second", ran(0), "absent", False))
        self.assertEqual(text.count("FAIL: "), 2)
        self.assertTrue(text.endswith("negative control: 2 case(s) FAILED\n"))
        self.assertEqual(rc, 1)


class ForcedFailure(unittest.TestCase):
    def test_tier_floor_driver_reports_the_miss_runs_the_rest_and_exits_1(self):
        """One impossible token first, on a copy the checker still flags (exit 1,
        so only the token misses), then a case that passes."""
        forced = [("forced failure", tier_floor.rewrite(tier_floor.set_key("tier", "T2")),
                   False, "no such token: negctl-report self-test"),
                  ("later case", lambda t: None, True, "floor:")]
        saved = tier_floor.cases
        tier_floor.cases = lambda: forced
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = tier_floor.main()
        finally:
            tier_floor.cases = saved
        self.assertEqual(out.getvalue(),
                         "FAIL: forced failure (exit 1, expected token"
                         " 'no such token: negctl-report self-test')\n"
                         "      stdout: TIER T2: published tier must be T1\n"
                         "      stderr: \n"
                         "ok  : later case (exit 0, expected token 'floor:')\n"
                         "negative control: 1 case(s) FAILED\n")
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()

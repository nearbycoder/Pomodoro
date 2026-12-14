"""Black-box tests against the shipped Oil/Crude process, with a virtual clock."""
import json
import os
import subprocess
import unittest
from pathlib import Path

CORE = Path(os.environ.get("POMODORA_CORE", Path(__file__).resolve().parents[1] / ".build/PomodoraCore"))


def run(now, key="refresh", value=0, snapshot=(), *, valid=True):
    command = [str(CORE), str(now), key, str(value), *map(str, snapshot)]
    result = subprocess.run(command, capture_output=True, timeout=3)
    if not valid:
        assert result.returncode != 0 and not result.stdout, command
        return
    assert result.returncode == 0, result.stderr
    state = json.loads(result.stdout)
    state["tree"] = {item["key"]: item for item in state["controls"]["children"]}
    return state


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.t = 1797260921000
        self.state = run(self.t)

    def step(self, action="refresh", value=0, *, after=0):
        self.t += after
        self.state = run(self.t, action, value, self.state["snapshot"])
        return self.state

    def end(self):
        return self.step(after=self.state["deadline"] - self.t)

    def test_controls_and_layout(self):
        self.assertEqual(self.state["remaining"], 1_500_000)
        tree = self.state["tree"]
        self.assertEqual(len(tree), 23)
        self.assertIn("selected", tree["focus"]["states"])
        self.assertEqual(tree["toggle"]["name"], "Start")
        boxes = []
        for key, item in tree.items():
            if "bounds" not in item:
                continue
            x, y, w, h = item["bounds"]
            self.assertTrue(0 <= x < x + w <= 600 and 0 <= y < y + h <= 600)
            for a, b, c, d, other in boxes:
                self.assertFalse(x < a+c and x+w > a and y < b+d and y+h > b, (key, other))
            boxes.append((x, y, w, h, key))

    def test_pause_resume_reset(self):
        self.assertEqual(self.step("toggle")["tree"]["toggle"]["name"], "Pause")
        self.assertEqual(self.step(after=59_789)["remaining"], 1_440_211)
        self.assertEqual(self.step("toggle", after=42)["remaining"], 1_440_169)
        self.assertEqual(self.step(after=999_999_999)["remaining"], 1_440_169)
        self.assertEqual(self.state["tree"]["toggle"]["name"], "Resume")
        self.assertEqual(self.step("toggle")["deadline"], self.t + 1_440_169)
        self.assertEqual(self.step("reset", after=9999)["remaining"], 1_500_000)
        self.assertEqual(self.state["status"], 0)
        self.assertEqual(self.state["finished"], 0)

    def test_full_cycle(self):
        for index in range(1, 5):
            self.assertEqual(self.state["round"], index)
            self.step("toggle")
            self.assertEqual(self.step(after=1_499_999)["remaining"], 1)
            result = self.end()
            self.assertEqual((result["finished"], result["finishedDuration"]), (1, 1_500_000))
            self.assertEqual(result["finishedAt"], self.t)
            self.assertEqual(result["mode"], 2 if index < 4 else 3)
            self.assertEqual(result["remaining"], 300_000 if index < 4 else 900_000)
            self.assertEqual(self.step()["finished"], 0)
            self.step("toggle")
            self.assertEqual(self.end()["mode"], 1)
            self.assertEqual(self.state["status"], 0)
        self.assertEqual(self.state["round"], 1)

    def test_switch_and_skip(self):
        self.step("toggle")
        self.assertEqual(self.step("focus", after=10_000)["remaining"], 1_490_000)
        self.assertEqual(self.step("skip")["mode"], 2)
        self.assertEqual(self.state["finished"], 0)
        self.assertEqual(self.step("skip")["round"], 1)
        self.assertEqual(self.step("long")["remaining"], 900_000)
        self.assertIn("selected", self.state["tree"]["long"]["states"])
        self.step("toggle")
        self.assertEqual(self.step("short", after=500)["status"], 0)
        self.assertEqual(self.step("focus")["round"], 1)

    def test_duration_and_switches(self):
        self.assertEqual(self.step("focusMinutes", 999)["duration"], 7_200_000)
        self.assertEqual(self.step("focusMinutes", 0)["duration"], 60_000)
        self.step("toggle")
        self.step("focusMinutes", 15, after=25_000)
        self.assertEqual(self.state["remaining"], 35_000)
        self.assertEqual(self.step("reset")["duration"], 900_000)
        self.step("cycle", 2)
        self.step("shortMinutes", 2)
        self.step("longMinutes", 40)
        self.step("autoBreak")
        self.step("autoFocus")
        self.step("toggle")
        self.assertEqual(self.end()["remaining"], 120_000)
        self.assertEqual(self.state["status"], 1)
        self.assertEqual(self.end()["mode"], 1)
        self.assertEqual(self.state["status"], 1)
        self.assertEqual(self.end()["remaining"], 2_400_000)
        self.assertEqual(self.state["mode"], 3)
        self.assertEqual(self.state["status"], 1)

    def test_late_wake_only_credits_one_interval(self):
        self.step("autoBreak")
        self.step("autoFocus")
        expected = self.step("toggle")["deadline"]
        result = self.step(after=86_400_000)
        self.assertEqual(result["finishedAt"], expected)
        self.assertEqual(result["round"], 2)
        self.assertEqual(result["status"], 0)
        self.assertEqual(self.step(after=86_400_000)["finished"], 0)

    def test_click_at_boundary_and_backwards_clock(self):
        self.step("toggle")
        self.step(after=250)
        self.assertEqual(self.step(after=-8000)["remaining"], 1_499_750)
        self.assertEqual(self.step("toggle", after=1_499_750)["status"], 0)
        self.assertEqual(self.state["mode"], 2)
        self.assertEqual(self.state["finished"], 1)

    def test_rejection(self):
        run(0, "noSuchControl", valid=False)
        run(0, "brand", valid=False)
        run(0, "toggle", 12, valid=False)
        run(0, snapshot=[0] * 15, valid=False)
        run(0, snapshot=[1] * 14, valid=False)
        run(-1, valid=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)

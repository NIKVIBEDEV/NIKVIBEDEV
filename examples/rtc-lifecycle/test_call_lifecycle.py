import unittest
from call_lifecycle import State, transition


class LifecycleTests(unittest.TestCase):
    def test_accept_and_end(self):
        self.assertEqual(transition(State.RINGING, "accept"), State.ACTIVE)
        self.assertEqual(transition(State.ACTIVE, "end"), State.ENDED)

    def test_no_answer(self):
        self.assertEqual(transition(State.RINGING, "timeout"), State.TIMED_OUT)

    def test_reject_and_cancel(self):
        self.assertEqual(transition(State.RINGING, "reject"), State.REJECTED)
        self.assertEqual(transition(State.RINGING, "cancel"), State.CANCELLED)

    def test_duplicate_accept_and_stale_timeout(self):
        self.assertEqual(transition(State.ACTIVE, "accept"), State.ACTIVE)
        self.assertEqual(transition(State.ACTIVE, "timeout"), State.ACTIVE)

    def test_terminal_states_do_not_reopen(self):
        for state in (State.REJECTED, State.CANCELLED, State.TIMED_OUT, State.ENDED):
            for event in ("accept", "reject", "cancel", "timeout", "end"):
                with self.subTest(state=state, event=event):
                    self.assertEqual(transition(state, event), state)

    def test_unknown_event(self):
        with self.assertRaises(ValueError):
            transition(State.RINGING, "unknown")


if __name__ == "__main__":
    unittest.main()

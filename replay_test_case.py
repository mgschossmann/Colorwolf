#!/usr/bin/env python3
import json
import sys
import time
from common import util
from common import settings
from engine import main_loop
import engine.pipeline
import engine.io_setup
from engine.feedback_recorder import FeedbackRecorder
from engine.model_player import ModelPlayer


def fake_monotonic_time(monotonic_time):
    time.monotonic = lambda : monotonic_time


class TestCaseReplayingFeedbackRecorder(FeedbackRecorder):
    def __init__(self):
        self.expected_compilation_feedback = []
        self.expected_execution_feedback = []

    def record_compilation_feedback(self, compilation_feedback):
        expected = self.expected_compilation_feedback.pop(0)
        actual = json.loads(json.dumps(compilation_feedback))
        if expected != actual:
            print(util.ansi_red_bold("Replaying test case yields difference in compilation feedback"))
            print(expected)
            print(actual)
            sys.exit(1)

    def record_execution_feedback(self, feedback_buffers, time_measurements, monotonic_time):
        assert len(self.expected_compilation_feedback) == 0
        expected = self.expected_execution_feedback.pop(0)
        actual = json.loads(json.dumps(feedback_buffers))
        if expected != actual:
            print(util.ansi_red_bold("Replaying test case yields difference in execution feedback"))
            print(expected)
            print(actual)
            sys.exit(1)

    def expect_compilation_feedback(self, compilation_feedback):
        self.expected_compilation_feedback.append(compilation_feedback)

    def expect_execution_feedback(self, feedback_buffers):
        self.expected_execution_feedback.append(feedback_buffers)


def replay_events_in_mainloop(ml, events, feedback_recorder, model_player):
    ml.io_setup.initialize(ml)

    ml.programm_running = True
    ml.ticknumber = 0
    
    ml.error_last_time = False

    ml.set_all_changed = True

    try:
        for (event_kind, *event_data) in events:
            assert ml.programm_running
            if event_kind == "model_change":
                model_player.dispatch(*event_data)
            if event_kind == "execution_feedback":
                feedback_buffers, monotonic_time = event_data
                fake_monotonic_time(monotonic_time)
                feedback_recorder.expect_execution_feedback(feedback_buffers)
                ml.compute_frame()
            if event_kind == "compilation_feedback":
                feedback_recorder.expect_compilation_feedback(event_data[0])
        assert not ml.programm_running
    finally:
        ml.io_setup.deinitialize()


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <recorded_test_case.json>", file=sys.stderr)
        return 1

    engine_io_setup = engine.io_setup.IOSetup()

    ml = main_loop.MainLoop(
        settings.execution_frequency,
        None,
        engine_io_setup,
        backend="nsvm",
        print_timings=False
    )

    with open(sys.argv[1], "r") as input_file:
        events = json.load(input_file)


    feedback_recorder = TestCaseReplayingFeedbackRecorder()
    model_player = ModelPlayer(ml, ml.model)
    ml.set_feedback_recorder(feedback_recorder)

    replay_events_in_mainloop(ml, events, feedback_recorder, model_player)



if __name__ == "__main__":
    sys.exit(main())

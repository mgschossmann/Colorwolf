import sys
import selectors
import time

from common import util
from common import settings
from engine import values
from engine.variable import Variable
from common.model.values import DatatypeId
from engine.model import Model
from common.timing_statistics import TimingStatistics


class MainLoop:
    def __init__(self, frequency, pipeline=None, io_setup=None, backend="python", print_timings=False):
        self.model = Model(self, pipeline, io_setup)
        self.backend = backend
        self.frequency = frequency
        self.timing_analysis_refresh_interval = int(frequency * settings.timing_analysis_refresh_interval)
        self.sel = selectors.DefaultSelector()
        self.feedback_recorder = None

        self.ticknumber = 0
        self.programm_running = False
        self.event_indicator = 0
        self.global_reset_requested = True

        self.current_monotonic_time = 0

        self.print_timings = print_timings

        self.hidden_time_variable = Variable("time", DatatypeId.FLOAT, None, None)
        self.hidden_ticknumber_variable = Variable("ticknumber", DatatypeId.INTEGER, None, None)
        self.hidden_event_indicator_variable = Variable("event indicator", DatatypeId.INTEGER, None, None)
        self.hidden_global_reset_event_variable = Variable("global reset", DatatypeId.EVENT, None, None)

        self.timing_statistics = TimingStatistics()

    @property
    def pipeline(self):
        return self.model.pipeline

    @property
    def io_setup(self):
        return self.model.io_setup

    def run(self):
        self.io_setup.initialize(self)

        self.programm_running = True
        self.ticknumber = 0
        
        self.error_last_time = False

        self.set_all_changed = True

        if self.print_timings:
            print("\n\n\n\n\n")

        frame_target_time = time.monotonic()
        try:
            while self.programm_running:
                with util.PrintException("Uncatched error in main loop:"):
                    events = self.sel.select(frame_target_time - time.monotonic())
                    for key, mask in events:
                        key.data(key.fileobj, mask)
                    monotonic_time = time.monotonic()
                    if monotonic_time >= frame_target_time:
                        if monotonic_time >= frame_target_time + 1 / self.frequency:
                            num_frames = int((monotonic_time - frame_target_time) * self.frequency)
                            print(f"Skipped computation of {num_frames} frames")
                            frame_target_time += num_frames / self.frequency
                        self.compute_frame()
                        frame_target_time += 1 / self.frequency

        except KeyboardInterrupt:
            print("\b\bExiting...")
        finally:
            self.io_setup.deinitialize()
            self.sel.close()

    def set_feedback_recorder(self, queue):
        self.feedback_recorder = queue
        self.pipeline.reset_cached_compilation_feedback()
        self.pipeline.invalidate_all_compilation_feedback()

    def compute_frame(self):
        self.ticknumber += 1
        self.hidden_ticknumber_variable.values = [values.Integer(self.ticknumber)]

        if self.error_last_time:
            self.set_all_changed = True

        error_this_time = False

        time_before_compilation = time.perf_counter_ns()

        try:
            if self.backend == "python":
                self.pipeline.compile_if_needed(self)
            if self.backend == "nsvm":
                self.pipeline.compile_if_needed_nsvm(self)
        except KeyboardInterrupt:
            raise
        except BaseException:
            if not self.error_last_time:
                util.print_error_message("Error during compilation:")
            # ensure that no invalid compilation results leak into the next compilation
            self.pipeline.invalidate_all_compilation_results()
            error_this_time = True

        time_after_compilation = time.perf_counter_ns()

        if self.feedback_recorder is not None:
            if self.backend == "nsvm":
                compilation_feedback = self.pipeline.collect_compilation_feedback()
                if compilation_feedback is not None:
                    self.feedback_recorder.record_compilation_feedback(compilation_feedback)

        time_before_initialization = time.perf_counter_ns()

        self.pipeline.reset_event_counters()
        self.io_setup.dispatch_input_values(self.pipeline)
        self.pipeline.reset_variables()

        self.hidden_event_indicator_variable.values = [values.Integer(self.event_indicator)]
        self.event_indicator = 0

        self.hidden_global_reset_event_variable.values = [values.Event(self.global_reset_requested)]
        self.global_reset_requested = False

        time_after_initialization = time.perf_counter_ns()

        self.current_monotonic_time = time.monotonic()
        self.hidden_time_variable.values = [values.Float(self.current_monotonic_time)]
        if not error_this_time:
            # If compilation failed due to a bug, we skip execution, since the generated code might be 
            # faulty and cause the whole program to crash
            try:
                if self.backend == "python":
                    self.pipeline.execute(self)
                if self.backend == "nsvm":
                    self.pipeline.execute_nsvm(self)
            except KeyboardInterrupt:
                raise
            except BaseException:
                if not self.error_last_time:
                    util.print_error_message("Error during execution:")
                error_this_time = True

        time_after_execution = time.perf_counter_ns()

        if not error_this_time:
            if self.error_last_time:
                print(util.ansi_green("Resuming Operation\n\n\n"), file=sys.stderr)

        self.error_last_time = error_this_time

        if self.backend == "python":
            self.pipeline.detect_output_changes(self.set_all_changed)
        if self.backend == "nsvm":
            self.pipeline.detect_output_changes_nsvm(self.set_all_changed)
        self.set_all_changed = False

        if not error_this_time:
            self.io_setup.send_output_values(self.pipeline)
        else:
            self.io_setup.resend_previous_output_values()

        if self.backend == "nsvm":
            self.pipeline.swap_variable_buffers()

        time_after_output = time.perf_counter_ns()

        time_measurements = (
            time_before_compilation,
            time_after_compilation,
            time_before_initialization,
            time_after_initialization,
            time_after_execution,
            time_after_output
        )

        if self.feedback_recorder is not None:
            if self.backend == "nsvm":
                feedback_buffers = self.pipeline.collect_feedback_buffers()
                self.feedback_recorder.record_execution_feedback(feedback_buffers, time_measurements, self.current_monotonic_time)

        self.timing_statistics.provide_measurements(*time_measurements)

        if self.timing_statistics.num_measurements == self.timing_analysis_refresh_interval:
            if not error_this_time:
                if self.print_timings:
                    print("\x1b[6A\r" + util.ansi_end_color, end="")

                    compilation_text = (
                        "compilation     : " +
                        util.nanoseconds_to_human_readable(self.timing_statistics.max_compilation_timings, precision=2)
                    )
                    initialization_text = (
                        "initialization  : " +
                        util.nanoseconds_to_human_readable(self.timing_statistics.avg_pipeline_initialization_timings, precision=2)
                    )
                    execution_text = (
                        "execution       : " +
                        util.nanoseconds_to_human_readable(self.timing_statistics.avg_pipeline_execution_timings, precision=2)
                    )
                    output_text = (
                        "output          : " +
                        util.nanoseconds_to_human_readable(self.timing_statistics.avg_pipeline_output_timings, precision=2)
                    )
                    avg_cylce_text = (
                        "avg cylce       : " +
                        util.nanoseconds_to_human_readable(self.timing_statistics.avg_cycle_duration, precision=2)
                    )
                    max_jitter_text = (
                        "max jitter      : " +
                        util.nanoseconds_to_human_readable(self.timing_statistics.max_cycle_jitter, precision=2)
                    )

                    print(compilation_text)
                    print(initialization_text)
                    print(execution_text)
                    print(output_text)
                    print(avg_cylce_text)
                    print(max_jitter_text)

            self.timing_statistics.reset_measurements()

    def stop(self):
        self.programm_running = False

    def set_frequency(self, frequency):
        self.frequency = frequency
        self.timing_analysis_refresh_interval = int(frequency * settings.timing_analysis_refresh_interval)

    def set_backend(self, backend):
        assert backend in "python", "nsvm"
        self.backend = backend

    def trigger_event(self, event_identifier):
        if self.event_indicator != 0:
            print("Dropping event from UI. Only one event per frame can be sent to nsvm")
        self.event_indicator = event_identifier

    def request_global_reset(self):
        self.global_reset_requested = True

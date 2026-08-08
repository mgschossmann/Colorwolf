def avg(x):
    return sum(x) / len(x)

class TimingStatistics:
    def __init__(self):
        self.previous_measurement_valid = False
        self.last_time_after_output = 0
        self.reset_measurements()
        self.measured_pipeline_compilation_timings = []
        self.measured_pipeline_initialization_timings = []
        self.measured_pipeline_execution_timings = []
        self.measured_pipeline_output_timings = []
        self.measured_cycle_durations = []

    def provide_measurements(
        self,
        time_before_compilation,
        time_after_compilation,
        time_before_initialization,
        time_after_initialization,
        time_after_execution,
        time_after_output,
    ):
        if self.previous_measurement_valid:
            self.measured_pipeline_compilation_timings.append(time_before_initialization - time_before_compilation)
            self.measured_pipeline_initialization_timings.append(time_after_initialization - time_before_initialization)
            self.measured_pipeline_execution_timings.append(time_after_execution - time_after_initialization)
            self.measured_pipeline_output_timings.append(time_after_output - time_after_execution)
            self.measured_cycle_durations.append(time_after_output - self.last_time_after_output)
        self.previous_measurement_valid = True
        self.last_time_after_output = time_after_output

    def reset_measurements(self):
        self.measured_pipeline_compilation_timings = []
        self.measured_pipeline_initialization_timings = []
        self.measured_pipeline_execution_timings = []
        self.measured_pipeline_output_timings = []
        self.measured_cycle_durations = []

    @property
    def num_measurements(self):
        return len(self.measured_pipeline_initialization_timings)

    @property
    def max_compilation_timings(self):
        return max(self.measured_pipeline_compilation_timings)

    @property
    def avg_pipeline_initialization_timings(self):
        return avg(self.measured_pipeline_initialization_timings)

    @property
    def avg_pipeline_execution_timings(self):
        return avg(self.measured_pipeline_execution_timings)

    @property
    def avg_pipeline_output_timings(self):
        return avg(self.measured_pipeline_output_timings)

    @property
    def avg_cycle_duration(self):
        return avg(self.measured_cycle_durations)

    @property
    def max_cycle_jitter(self):
        return max(abs(x - self.avg_cycle_duration) for x in self.measured_cycle_durations)

from gi.repository import Gtk

from common import util

class Statusbar(Gtk.Box):
    def __init__(self):
        super().__init__()
        self.set_name('statusbar')
        
        self.compilation_timings_label = Gtk.Label(label="initialization: ")
        self.initialization_timings_label = Gtk.Label(label="initialization: ")
        self.execution_timings_label = Gtk.Label(label="execution: ")
        self.output_timings_label = Gtk.Label(label="output: ")
        self.cycle_duration_label = Gtk.Label(label="cycle: ")
        self.cycle_jitter_label = Gtk.Label(label="jitter: ")

        self.compilation_timings_label.set_margin_top(2)
        self.compilation_timings_label.set_margin_bottom(2)

        self.initialization_timings_label.set_margin_top(2)
        self.initialization_timings_label.set_margin_bottom(2)

        self.execution_timings_label.set_margin_top(2)
        self.execution_timings_label.set_margin_bottom(2)

        self.output_timings_label.set_margin_top(2)
        self.output_timings_label.set_margin_bottom(2)

        self.cycle_duration_label.set_margin_top(2)
        self.cycle_duration_label.set_margin_bottom(2)

        self.cycle_jitter_label.set_margin_top(2)
        self.cycle_jitter_label.set_margin_bottom(2)

        self.inner_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.pack_end(self.inner_box, True, True, 0)

        self.inner_box.set_margin_start(8)
        self.inner_box.set_margin_end(8)

        self.inner_box.set_spacing(4)

        self.inner_box.pack_end(self.output_timings_label, False, False, 0)
        self.inner_box.pack_end(Gtk.Separator(), False, False, 0)
        self.inner_box.pack_end(self.execution_timings_label, False, False, 0)
        self.inner_box.pack_end(Gtk.Separator(), False, False, 0)
        self.inner_box.pack_end(self.initialization_timings_label, False, False, 0)
        self.inner_box.pack_end(Gtk.Separator(), False, False, 0)
        self.inner_box.pack_end(self.compilation_timings_label, False, False, 0)
        self.inner_box.pack_end(Gtk.Separator(), False, False, 0)
        self.inner_box.pack_end(self.cycle_duration_label, False, False, 0)
        self.inner_box.pack_end(Gtk.Separator(), False, False, 0)
        self.inner_box.pack_end(self.cycle_jitter_label, False, False, 0)
        self.inner_box.pack_end(Gtk.Separator(), False, False, 0)

    def set_timings(self, c_timings, i_timings, e_timings, o_timings, c_duration, c_jitter):
        compilation_text = "compilation: " + util.nanoseconds_to_human_readable(c_timings, precision=2)
        initialization_text = "initialization: " + util.nanoseconds_to_human_readable(i_timings, precision=2)
        execution_text = "execution: " + util.nanoseconds_to_human_readable(e_timings, precision=2)
        output_text = "output: " + util.nanoseconds_to_human_readable(o_timings, precision=2)
        cycle_text = "cycle: " + util.nanoseconds_to_human_readable(c_duration, precision=2)
        jitter_text = "max jitter: " + util.nanoseconds_to_human_readable(c_jitter, precision=2)

        self.compilation_timings_label.set_text(compilation_text)
        self.initialization_timings_label.set_text(initialization_text)
        self.execution_timings_label.set_text(execution_text)
        self.output_timings_label.set_text(output_text)
        self.cycle_duration_label.set_text(cycle_text)
        self.cycle_jitter_label.set_text(jitter_text)
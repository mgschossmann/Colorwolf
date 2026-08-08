import os

from gi.repository import Gtk
from gi.repository import Gdk

from editor.pipeline import Pipeline
from editor import pipeline_step
from editor.model import Model

from .graph_view import GraphView
from .io.io_view import IOView
from .statusbar import Statusbar
from . import file_dialogs
from .group_filter_dialog import GroupFilterDialog
from common.timing_statistics import TimingStatistics
from common import settings


class EditorUI:
    def __init__(self, pipeline=None, io_setup=None, recorder=None):
        self.recorder = recorder

        self.model = Model(self, recorder, pipeline, io_setup)
        self.timing_statistics = TimingStatistics()
        self.accel_group = Gtk.AccelGroup()

        self.menu_File = Gtk.Menu()
        menuitem_New = Gtk.MenuItem.new_with_label("New")
        self.menu_File.attach(menuitem_New, 0, 1, 0, 1)
        menuitem_Load = Gtk.MenuItem.new_with_label("Load ...")
        self.menu_File.attach(menuitem_Load, 0, 1, 1, 2)
        menuitem_Save = Gtk.MenuItem.new_with_label("Save")
        self.menu_File.attach(menuitem_Save, 0, 1, 2, 3)
        menuitem_SaveAs = Gtk.MenuItem.new_with_label("Save as ...")
        self.menu_File.attach(menuitem_SaveAs, 0, 1, 3, 4)
        menuitem_ImportGroups = Gtk.MenuItem.new_with_label("Import groups ...")
        self.menu_File.attach(menuitem_ImportGroups, 0, 1, 4, 5)
        menuitem_ExportGroups = Gtk.MenuItem.new_with_label("Export groups ...")
        self.menu_File.attach(menuitem_ExportGroups, 0, 1, 5, 6)

        menuitem_New.connect("activate", self.callback_new)
        menuitem_Load.connect("activate", self.callback_load)
        menuitem_Save.connect("activate", self.callback_save)
        menuitem_SaveAs.connect("activate", self.callback_save_as)
        menuitem_ImportGroups.connect("activate", self.callback_group_import)
        menuitem_ExportGroups.connect("activate", self.callback_group_export)

        self.menu_View = Gtk.Menu()
        menuitem_IO = Gtk.MenuItem.new_with_label("Input / Output")
        self.menu_View.attach(menuitem_IO, 0, 1, 0, 1)

        self.graph_view = GraphView(self)
        self.statusbar = Statusbar()

        self.io_view = IOView(self.io_setup)
        menuitem_IO.connect("activate", lambda _: self.io_view.present())

        box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 0)
        box.pack_start(self.graph_view.get_widget(), True, True, 0)
        box.pack_end(self.statusbar, False, False, 0)

        self.window = Gtk.Window()
        self.window.set_default_size(1280, 960)
        self.window.maximize()
        self.window.add(box)
        self.window.connect("destroy", Gtk.main_quit)
        self.window.connect("key-press-event", self.handle_key_press)
        self.window.add_events(Gdk.EventMask.KEY_PRESS_MASK)
        self.window.add_accel_group(self.accel_group)

        menuitem_Load.add_accelerator("activate", self.accel_group, Gdk.KEY_O, Gdk.ModifierType.CONTROL_MASK, Gtk.AccelFlags.VISIBLE)
        menuitem_Save.add_accelerator("activate", self.accel_group, Gdk.KEY_S, Gdk.ModifierType.CONTROL_MASK, Gtk.AccelFlags.VISIBLE)
        menuitem_SaveAs.add_accelerator("activate", self.accel_group, Gdk.KEY_S, Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.SHIFT_MASK, Gtk.AccelFlags.VISIBLE)

        self.window.show_all()

        self.set_pipeline(self.pipeline)

    @property
    def pipeline(self):
        return self.model.pipeline

    @property
    def io_setup(self):
        return self.model.io_setup


    def run(self):
        try:
            Gtk.main()
        except KeyboardInterrupt:
            pass
        finally:
            self.model.terminate_program()



    def callback_new(self, menuitem):
        self.reset_pipeline()

    def callback_load(self, menuitem):
        new_pipeline = file_dialogs.load_pipeline_via_file_dialog(self.window)

        if new_pipeline is not None:
            self.set_pipeline(new_pipeline)
        else:
            print("failed to load pipeline")
        self.update_title()

    def callback_save(self, menuitem):
        if self.pipeline.filename is None:
            self.callback_save_as(menuitem)
        else:
            self.pipeline.save_to_file(self.pipeline.filename)
            self.update_title()

    def callback_save_as(self, menuitem):
        new_filename = file_dialogs.save_pipeline_via_file_dialog(self.window, self.pipeline)
        if new_filename is not None:
            self.pipeline.filename = new_filename
        self.update_title()

    def callback_group_import(self, menuitem):
        library_pipeline = file_dialogs.load_pipeline_via_file_dialog(self.window)
        if library_pipeline is None:
            return
        filtered_pipeline = GroupFilterDialog(self.window, library_pipeline).run()
        if filtered_pipeline is None:
            return

        # Try to serialize the pipeline, so that importing fails if the groups reference variables
        filtered_pipeline.generate_description()

        self.pipeline.import_groups_from_pipeline(filtered_pipeline)

    def callback_group_export(self, menuitem):
        filtered_pipeline = GroupFilterDialog(self.window, self.pipeline).run()
        if filtered_pipeline is not None:
            file_dialogs.save_pipeline_via_file_dialog(self.window, filtered_pipeline)

    def update_title(self):
        if self.pipeline is None:
            self.window.set_title("Colorwolf")
        elif self.pipeline.filename is None:
            unsaved_indicator = "*" if self.pipeline.unsaved_changes else ""
            self.window.set_title(f"{unsaved_indicator}(unsaved) - Colorwolf")
        else:
            unsaved_indicator = "*" if self.pipeline.unsaved_changes else ""
            name = os.path.basename(self.pipeline.filename)
            directory = os.path.dirname(self.pipeline.filename)
            self.window.set_title(f"{unsaved_indicator}{name} ({directory}) - Colorwolf")

    def handle_key_press(self, window, event):
        if window.propagate_key_event(event):
            return True
        return self.graph_view.nodearea.cb_event(self.graph_view.nodearea, event)

    def reset_pipeline(self):
        new_pipeline = Pipeline(initial_steps=[pipeline_step.Step(name="Step 1")])
        self.set_pipeline(new_pipeline)

    def set_pipeline(self, new_pipeline):
        self.model.set_pipeline(new_pipeline)

    def provide_time_measurements(self, time_measurements):
        self.timing_statistics.provide_measurements(*time_measurements)
        if self.timing_statistics.num_measurements == int(settings.execution_frequency * settings.timing_analysis_refresh_interval):
            self.statusbar.set_timings(
                self.timing_statistics.max_compilation_timings,
                self.timing_statistics.avg_pipeline_initialization_timings,
                self.timing_statistics.avg_pipeline_execution_timings,
                self.timing_statistics.avg_pipeline_output_timings,
                self.timing_statistics.avg_cycle_duration,
                self.timing_statistics.max_cycle_jitter
            )
            self.timing_statistics.reset_measurements()
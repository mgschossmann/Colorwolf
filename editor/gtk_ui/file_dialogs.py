from gi.repository import Gtk

from editor.pipeline import Pipeline


def load_pipeline_via_file_dialog(parent_window):   
    dialog = Gtk.FileChooserDialog(
        title="Open pipeline...", parent=parent_window, action=Gtk.FileChooserAction.OPEN
    )
    dialog.add_buttons(
        Gtk.STOCK_CANCEL,
        Gtk.ResponseType.CANCEL,
        Gtk.STOCK_OPEN,
        Gtk.ResponseType.OK,
    )

    filter_text = Gtk.FileFilter()
    filter_text.set_name("JSON files")
    filter_text.add_mime_type("application/json")
    dialog.add_filter(filter_text)

    response = dialog.run()
    if response == Gtk.ResponseType.OK:
        filename = dialog.get_filename()
        new_pipeline = Pipeline.load_from_file(filename)
    else:
        new_pipeline = None
    dialog.destroy()

    return new_pipeline


def save_pipeline_via_file_dialog(parent_window, pipeline):
    dialog = Gtk.FileChooserDialog(
        title="Save pipeline...", parent=parent_window, action=Gtk.FileChooserAction.SAVE
    )
    dialog.add_buttons(
        Gtk.STOCK_CANCEL,
        Gtk.ResponseType.CANCEL,
        Gtk.STOCK_SAVE,
        Gtk.ResponseType.OK,
    )

    dialog.set_do_overwrite_confirmation(True)
    dialog.set_modal(True)

    if pipeline.filename is not None:
        dialog.set_filename(pipeline.filename)
    else:
        dialog.set_current_name("Pipeline.json")

    filter_text = Gtk.FileFilter()
    filter_text.set_name("JSON files")
    filter_text.add_mime_type("application/json")
    dialog.add_filter(filter_text)

    return_value = None
    response = dialog.run()
    if response == Gtk.ResponseType.OK:
        filename = dialog.get_filename()
        pipeline.save_to_file(filename)
        return_value = filename
    
    dialog.destroy()
    return return_value

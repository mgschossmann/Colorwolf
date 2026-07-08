from functools import partial
import json

from gi.repository import Gtk
from gi.repository import Gdk

from editor.graph import Graph
from editor.graph_instance import GraphInstance
from editor import nodes

from .gtk_models.steps_treemodel import StepsTreeModel
from .sidebar import Sidebar
from .steps_list_view import StepsListView
from .groups_list_view import GroupsListView
from .variables_view import VariablesView
from .nodearea import Nodearea
from . import ui_util
from . import event_grabs



class GroupMenuCategory:
    def __init__(self, parent_graph):
        self.parent_graph = parent_graph
        self.subcategories = {}
        self.groups = []

    def append_group(self, submenu_location, group):
        if len(submenu_location) == 0:
            self.groups.append(group)
        else:
            if submenu_location[0] not in self.subcategories:
                self.subcategories[submenu_location[0]] = GroupMenuCategory(self.parent_graph)
            self.subcategories[submenu_location[0]].append_group(submenu_location[1:], group)

    def generate_menu(self, handle_node_append):
        menu = Gtk.Menu()
        position = 0

        for name in sorted(self.subcategories.keys()):
            menuitem = Gtk.MenuItem.new_with_label(name)
            submenu = self.subcategories[name].generate_menu(handle_node_append)
            menuitem.set_submenu(submenu)
            menu.attach(menuitem, 0, 1, 0+position, 1+position)
            position += 1

        if position != 0 and len(self.groups) > 0:
            menu.attach(Gtk.SeparatorMenuItem(), 0, 1, 0+position, 1+position)
            position += 1

        for group in self.groups:
            menuitem = Gtk.MenuItem.new_with_label(group.name.value)
            menuitem.connect("activate", lambda menu_item, node_type=partial(nodes.GroupInstanceNode, group) : handle_node_append(node_type))
            menu.attach(menuitem, 0, 1, 0+position, 1+position)
            position += 1
            if group.depends_on_graph(self.parent_graph):
                menuitem.set_sensitive(False)

        return menu

    def fill_treestore(self, model, parent=None):
        if parent is None:
            parent = model.append(None, ["Groups"])

        for name in sorted(self.subcategories.keys()):
            submenu_parent = model.append(parent, [name])
            self.subcategories[name].fill_treestore(model, submenu_parent)


class GraphView():
    def __init__(self, editor_ui):
        self.editor_ui = editor_ui

        # initialize with dummy
        self.graph = Graph()
        self.graph.register_graph_view(self)
        self.graph_instance = GraphInstance(self.graph)
        self.shows_dummy = True

        self.nodearea = Nodearea(self.graph, self)

        self.pipeline = editor_ui.pipeline

        self.steps_gtk_treemodel = StepsTreeModel(
            pipeline=self.pipeline,
            graph_view=self
        )



        self.steps_list_view = StepsListView(model=self.steps_gtk_treemodel, graph_view=self)
        self.groups_list_view = GroupsListView(pipeline=self.pipeline, graph_view=self)
        self.variables_view = VariablesView(self.pipeline, self)

        self.left_sidebar = Sidebar(self)
        
        self.right_sidebar = Gtk.Notebook()
        self.right_sidebar.append_page(self.steps_list_view, Gtk.Label(label="Steps"))
        self.right_sidebar.append_page(self.groups_list_view, Gtk.Label(label="Groups"))
        self.right_sidebar.append_page(self.variables_view, Gtk.Label(label="Variables"))
        

        
        menubar = Gtk.MenuBar()
        menuitem_File = Gtk.MenuItem.new_with_label("File")
        self.menuitem_Append = Gtk.MenuItem.new_with_label("Append")
        self.menuitem_Nodes = Gtk.MenuItem.new_with_label("Nodes")
        menuitem_View = Gtk.MenuItem.new_with_label("View")
        menubar.insert(menuitem_File, 0)
        menubar.insert(self.menuitem_Append, 1)
        menubar.insert(self.menuitem_Nodes, 2)
        menubar.insert(menuitem_View, 3)

        self.menu_Nodes = Gtk.Menu()
        menuitem_Delete = Gtk.MenuItem.new_with_label("Delete")
        menuitem_Delete.connect("activate", self.callback_node_delete)
        self.menu_Nodes.attach(menuitem_Delete, 0, 1, 0, 1)
        menuitem_Duplicate = Gtk.MenuItem.new_with_label("Duplicate")
        menuitem_Duplicate.connect("activate", self.callback_node_duplicate)
        self.menu_Nodes.attach(menuitem_Duplicate, 0, 1, 1, 2)
        menuitem_Copy = Gtk.MenuItem.new_with_label("Copy (experimental)")
        menuitem_Copy.connect("activate", self.callback_node_copy)
        self.menu_Nodes.attach(menuitem_Copy, 0, 1, 2, 3)
        menuitem_Paste = Gtk.MenuItem.new_with_label("Paste (experimental)")
        menuitem_Paste.connect("activate", self.callback_node_paste)
        self.menu_Nodes.attach(menuitem_Paste, 0, 1, 3, 4)
        self.menuitem_OpenGroup = Gtk.MenuItem.new_with_label("Open Group")
        self.menuitem_OpenGroup.connect("activate", self.callback_node_open_group)
        self.menu_Nodes.attach(self.menuitem_OpenGroup, 0, 1, 4, 5)

        menuitem_File.set_submenu(self.editor_ui.menu_File)
        self.update_append_menu()
        self.menuitem_Nodes.set_submenu(self.menu_Nodes)
        menuitem_View.set_submenu(self.editor_ui.menu_View)


        self.box = Gtk.Box.new(Gtk.Orientation.VERTICAL, 0)


        first_level_paned = Gtk.Paned.new(Gtk.Orientation.HORIZONTAL)
        second_level_paned = Gtk.Paned.new(Gtk.Orientation.HORIZONTAL)
        second_level_paned.props.position = 200
        second_level_paned.props.position_set = True


        second_level_paned.pack1(self.left_sidebar, False, False)
        second_level_paned.pack2(self.nodearea, True, True)

        first_level_paned.pack1(second_level_paned, True, True)
        first_level_paned.pack2(self.right_sidebar, False, True)

        self.box.pack_start(menubar, False, False, 0)
        self.box.pack_end(first_level_paned, True, True, 0)

        self.menuitem_Append.set_sensitive(False)
        self.menuitem_Nodes.set_sensitive(False)
        self.nodearea.set_graph_editable(False)

        menuitem_Delete.add_accelerator("activate", self.editor_ui.accel_group, Gdk.KEY_Delete, 0, Gtk.AccelFlags.VISIBLE)
        menuitem_Duplicate.add_accelerator("activate", self.editor_ui.accel_group, Gdk.KEY_D, Gdk.ModifierType.SHIFT_MASK, Gtk.AccelFlags.VISIBLE)
        menuitem_Copy.add_accelerator("activate", self.editor_ui.accel_group, Gdk.KEY_C, Gdk.ModifierType.CONTROL_MASK, Gtk.AccelFlags.VISIBLE)
        menuitem_Paste.add_accelerator("activate", self.editor_ui.accel_group, Gdk.KEY_V, Gdk.ModifierType.CONTROL_MASK, Gtk.AccelFlags.VISIBLE)


    def get_widget(self):
        return self.box


    def callback_node_delete(self, menu_item):
        self.graph.delete_selected_nodes()

    def callback_node_duplicate(self, menu_item):
        self.duplicate_and_move_nodes()

    def callback_node_copy(self, menu_item):
        self.graph.pipeline.generate_variable_ids()

        node_id_mapping = self.graph.selected_nodes.index
        description = self.graph.generate_description(lambda n: n in self.graph.selected_nodes, node_id_mapping)
        description_json = json.dumps(description)
        clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        clipboard.set_text(description_json, -1)

    def callback_node_paste(self, menu_item):
        clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        description_json = clipboard.wait_for_text()
        if description_json is None:
            return
        try:
            description = json.loads(description_json)
        except json.decoder.JSONDecodeError:
            return

        # this is buggy, the variable ids (and the groups) can have changed since copying
        variables_map = {v.variable_id: v for v in self.graph.pipeline.variables}
        new_graph = Graph.from_description(description, variables_map)
        new_graph.append_nodes_from_description(description, variables_map, self.graph.pipeline.groups)
        new_nodes = new_graph.nodes
        self.graph.merge_from(new_graph)
        self.graph.deselect_nodes()
        self.graph.select_nodes(new_nodes)

        self.left_sidebar.update_inputs()
        self.nodearea.rebuild_requested = True
        self.nodearea.queue_draw()

        self.graph.update_group_dependencies_if_needed()

    def callback_node_open_group(self, menu_item):
        if len(self.graph.selected_nodes) == 1:
            node = self.graph.selected_nodes[0]
            if node.is_group_instance_node():
                self.display_graph_instance(self.graph_instance.open_group(node))

    def duplicate_and_move_nodes(self):
        new_nodes = self.graph.duplicate_nodes(self.graph.selected_nodes)
        self.graph.deselect_nodes()
        self.graph.select_nodes(new_nodes)
        self.notify_selection_changed()

        event = ui_util.fake_click_event(self.nodearea)

        self.nodearea.add_event_grab(event_grabs.ModifiedMoveNodesEventGrab(
            self.nodearea, 
            event,
            new_nodes, 
        ))

    def handle_node_append(self, node_type):
        node_x = self.nodearea.graph_rect.x + self.nodearea.graph_rect.w/2
        node_y = self.nodearea.graph_rect.y + self.nodearea.graph_rect.h/2
        new_node = self.graph.new_node(node_type, node_x, node_y)
        new_node.rebuild_iwidgets()

        event = ui_util.fake_click_event(self.nodearea)

        self.nodearea.add_event_grab(event_grabs.AppendNodeEventGrab(
            self.nodearea,
            event,
            new_node,
       ))

        # trigger a rebuild of the ui
        self.nodearea.rebuild_requested = True
        self.nodearea.queue_draw()

        self.graph.update_group_dependencies_if_needed()


    def generate_append_menu(self, categories):
        menu = Gtk.Menu()
        for i, element in enumerate(categories):
            if isinstance(element, tuple):
                menuitem = Gtk.MenuItem.new_with_label(element[0])
                submenu = self.generate_append_menu(element[1])
                menuitem.set_submenu(submenu)
            else:
                menuitem = Gtk.MenuItem.new_with_label(element.node_classname)
                menuitem.connect("activate", lambda menu_item, node_type=element : self.handle_node_append(node_type))
                if element == nodes.GroupInputNode:
                    menuitem.set_sensitive(self.graph.is_group())
                if element == nodes.GroupOutputNode:
                    menuitem.set_sensitive(self.graph.is_group() and self.graph.num_group_output_nodes == 0)
            menu.attach(menuitem, 0, 1, 0+i, 1+i)
        return menu


    def generate_group_append_menu(self, groups):
        self.last_groups_menu_category = GroupMenuCategory(self.graph)
        for group in groups:
            if group.shown_in_menu:
                self.last_groups_menu_category.append_group(group.menu_location, group)
        return self.last_groups_menu_category.generate_menu(self.handle_node_append)

    def fill_menu_location_treestore(self, model):
        self.last_groups_menu_category.fill_treestore(model)


    def update_append_menu(self):
        if self.pipeline is None:
            groups = []
        else:
            groups = self.pipeline.groups
        
        self.menu_Append = self.generate_append_menu(nodes.categories)

        group_menuitem = Gtk.MenuItem.new_with_label("Groups")
        group_submenu = self.generate_group_append_menu(groups)
        group_menuitem.set_submenu(group_submenu)

        self.menu_Append.attach(group_menuitem, 0, 1, 0+len(nodes.categories), 1+len(nodes.categories))

        self.menuitem_Append.set_submenu(self.menu_Append)
        self.menu_Append.show_all()

    def update_nodes_menu(self):
        if len(self.graph.selected_nodes) == 1:
            node = self.graph.selected_nodes[0]
            if node.is_group_instance_node():
                self.menuitem_OpenGroup.set_sensitive(True)
                return
        
        self.menuitem_OpenGroup.set_sensitive(False)

    def notify_selection_changed(self):
        self.left_sidebar.update_inputs()
        self.update_nodes_menu()

    
    def display_dummy_graph_instance(self):
        if self.shows_dummy:
            return

        previous_graph = self.graph

        self.graph = Graph()
        self.graph_instance = GraphInstance(None)
        self.shows_dummy = True

        self.propagate_graph_change(previous_graph)


    def display_graph_instance(self, graph_instance):
        if self.graph_instance == graph_instance:
            return
        
        previous_graph = self.graph

        self.graph = graph_instance.graph
        self.graph_instance = graph_instance
        self.shows_dummy = False

        self.propagate_graph_change(previous_graph)
        self.update_append_menu()
        self.update_static_displays()
        self.update_displayed_constness()

    def propagate_graph_change(self, previous_graph):
        previous_graph.deregister_graph_view(self)

        self.menuitem_Append.set_sensitive(not self.shows_dummy)
        self.menuitem_Nodes.set_sensitive(not self.shows_dummy)
        self.nodearea.set_graph_editable(not self.shows_dummy)
        self.steps_list_view.set_current_graph(self.graph, not self.shows_dummy)

        self.nodearea.set_graph(self.graph)
        self.nodearea.queue_draw()

        self.steps_gtk_treemodel.notify_different_graph_shown(previous_graph, self.graph)

        self.groups_list_view.notify_different_graph_shown(previous_graph, self.graph, not self.shows_dummy)

        self.notify_selection_changed()

        self.graph.register_graph_view(self)

    def set_pipeline(self, pipeline):
        self.pipeline = pipeline
        self.variables_view.set_pipeline(self.pipeline)
        self.steps_gtk_treemodel.set_pipeline(self.pipeline)
        self.groups_list_view.set_pipeline(self.pipeline)

        self.update_append_menu()

    def update_static_displays(self):
        redraw_needed = self.graph.update_static_displays(self.graph_instance)
        if redraw_needed:
            self.nodearea.rebuild_requested = True
            self.nodearea.queue_draw()

    def update_dynamic_displays(self, feedback_buffers):
        redraw_needed = self.graph.update_dynamic_displays(self.graph_instance, feedback_buffers)
        if redraw_needed:
            self.nodearea.rebuild_requested = True
            self.nodearea.queue_draw()

    def update_displayed_constness(self):
        redraw_needed = self.graph.update_displayed_constness(self.graph_instance)
        if redraw_needed:
            self.nodearea.rebuild_requested = True
            self.nodearea.queue_draw()
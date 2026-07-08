from .widget import Widget
from common import mutable
import math

class SingleContainer(Widget):
    def __init__(self, child=None, *, wdclass="single_container", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
        self.set_child(child)
    
    def set_child(self, child):
        self._child = child
    
    def recalc_function(self, rcd):
        if self._child is not None:
            self._child.recalculate(self._size, self._position, rcd)

    def rebuild(self, new_datasource):
        super().rebuild(new_datasource)
        if self._child is not None:
            self._child.rebuild(new_datasource)

    def draw(self, cr):
        if self._child is not None:
            self._child.draw(cr)

    def get_required_size(self, rcd):
        if self._child is not None:
            return self._child.get_required_size(rcd)
        return mutable.Size(0, 0)
    
    def handle_event(self, event, relpos):
        if self._child is not None:
            return self._child.propagate_event(event)
        return False


class Multi1DContainer(Widget):
    def __init__(self, children=[], *, wdclass="multi1d_container", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
        self._children = children
    
    def add_child(self, child):
        self._children.append(child)

    def remove_child(self, child):
        if child in self._children:
            self._children.remove(child)

    def rebuild(self, new_datasource):
        super().rebuild(new_datasource)
        for child in self._children:
            child.rebuild(new_datasource)

    def handle_event(self, event, relpos):
        for child in reversed(self._children):
            if child.propagate_event(event):
                return True
        return False


class Multi1DContainerDynamic(Widget):
    def __init__(self, *, wdclass="multi1d_container", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
        self.default_data_update("child_list", [])
        self._children = []

    def rebuild(self, new_datasource):
        super().rebuild(new_datasource)
        child_list = self.fetch_child_list()
        self._children = []
        for child_datasource, child_widget_type in child_list:
            new_child = child_widget_type()
            self._children.append(new_child)
            new_child.rebuild(child_datasource)

    def fetch_child_list(self):
        child_list = self.get_data("child_list")
        child_widget_type = self.get_data("child_type")

        return [(child_datasource, child_widget_type) for child_datasource in child_list]

    def handle_event(self, event, relpos):
        for child in reversed(self._children):
            if child.propagate_event(event):
                return True
        return False


class _OverlayMixin():
    def draw(self, cr):
        for child in self._children:
            child.draw(cr)
        
    def recalc_function(self, rcd):
        for child in self._children:
            child.recalculate(self._size, self._position, rcd)

    def get_required_size(self, rcd):
        max_width = 0
        max_height = 0
        for child in self._children:
            size = child.get_required_size(rcd)
            if max_width < size.w:
                max_width = size.w
            if max_height < size.h:
                max_height = size.h
        return mutable.Size(max_width, max_height)
    

class _GenericListMixin():
    def draw(self, cr):
        for child, child_rect in self._drawn_children:
            self.draw_child(child_rect, cr, child)


class _VerticalListMixin(_GenericListMixin):        
    def recalc_function(self, rcd):
        offset = 0
        self._drawn_children = []
        for child in self._children:
            if offset <= self._size.h:
                size = child.get_required_size(rcd)
                child_rect = mutable.Rect(0, offset, self._size.w, size.h)
                offset += size.h
                child.recalculate(child_rect.size(), self._position + child_rect.position(), rcd)
                self._drawn_children.append((child, child_rect))
            else:
                child_rect = mutable.Rect(0, offset, 0, 0)
                child.recalculate(child_rect.size(), self._position + child_rect.position(), rcd)

    def get_required_size(self, rcd):
        max_width = 0
        height = 0
        for child in self._children:
            size = child.get_required_size(rcd)
            if max_width < size.w:
                max_width = size.w
            height += size.h
        return mutable.Size(max_width, height)


class _HorizontalListMixin(_GenericListMixin):
    def recalc_function(self, rcd):
        offset = 0
        self._drawn_children = []
        for child in self._children:
            if offset <= self._size.w:
                size = child.get_required_size(rcd)
                child_rect = mutable.Rect(offset, 0, size.w, self._size.h)
                offset += size.w
                child.recalculate(child_rect.size(), self._position + child_rect.position(), rcd)
                self._drawn_children.append((child, child_rect))
            else:
                child_rect = mutable.Rect(offset, 0, 0, 0)
                child.recalculate(child_rect.size(), self._position + child_rect.position(), rcd)

    def get_required_size(self, rcd):
        max_height = 0
        width = 0
        for child in self._children:
            size = child.get_required_size(rcd)
            if max_height < size.h:
                max_height = size.h
            width += size.w
        return mutable.Size(width, max_height)



class Overlay(_OverlayMixin, Multi1DContainer):
    def __init__(self, children=[], *, wdclass="overlay", **kwargs):
        super().__init__(children, wdclass=wdclass, **kwargs)

class OverlayDynamic(_OverlayMixin, Multi1DContainerDynamic):
    def __init__(self, *, wdclass="overlay_dynamic", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)


class VerticalList(_VerticalListMixin, Multi1DContainer):
    def __init__(self, children=[], *, wdclass="vertical_list", **kwargs):
        super().__init__(children, wdclass=wdclass, **kwargs)

class VerticalListDynamic(_VerticalListMixin, Multi1DContainerDynamic):
    def __init__(self, *, wdclass="vertical_list_dynamic", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)


class HorizontalList(_HorizontalListMixin, Multi1DContainer):
    def __init__(self, children=[], *, wdclass="horizontal_list", **kwargs):
        super().__init__(children, wdclass=wdclass, **kwargs)

class HorizontalListDynamic(_HorizontalListMixin, Multi1DContainerDynamic):
    def __init__(self, *, wdclass="horizontal_list_dynamic", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)


class Padding(SingleContainer):
    def __init__(self, child=None, *, wdclass="padding", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)
        self.default_data_update("child_padding", mutable.Padding(0, 0, 0, 0))
    
    def draw(self, cr):
        if self._will_draw_child:
            self.draw_child(self._child_rect, cr, self._child)

    def _get_child_padding(self, rcd):
        return self.get_data("child_padding")

    def recalc_function(self, rcd):
        self._child_padding = self._get_child_padding(rcd)
        self._child_rect = mutable.Rect(0, 0, 0, 0)
        self._child_rect.x = self._child_padding.left
        self._child_rect.y = self._child_padding.top
        self._child_rect.w = self._size.w - self._child_padding.left - self._child_padding.right
        self._child_rect.h = self._size.h - self._child_padding.top - self._child_padding.bottom
        
        self._will_draw_child = True
        if self._child is None:
            self._will_draw_child = False
        if self._child_rect.w <= 0 or self._child_rect.h <= 0:
            self._will_draw_child = False
        
        if self._child is not None:
            self._child.recalculate(self._child_rect.size(), self._position + self._child_rect.position(), rcd)

    def get_required_size(self, rcd):
        _child_padding = self._get_child_padding(rcd)
        if self._child is not None:
            child_req_size = self._child.get_required_size(rcd)
        else:
            child_req_size = mutable.Size(0, 0)
        return mutable.Size(
            _child_padding.left + child_req_size.w + _child_padding.right,
            _child_padding.top + child_req_size.h + _child_padding.bottom
          )


class PaddingScaled(Padding):
    def __init__(self, child=None, *, wdclass="padding_scaled", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)

    def _get_child_padding(self, rcd):
        unscaled_padding = self.get_data("child_padding")
        scale = rcd["scale"].value
        padding = mutable.Padding(0, 0, 0, 0)
        padding.left = math.ceil(unscaled_padding.left*scale)
        padding.right = math.ceil(unscaled_padding.right*scale)
        padding.top = math.ceil(unscaled_padding.top*scale)
        padding.bottom = math.ceil(unscaled_padding.bottom*scale)
        return padding


class PositionAndSize(SingleContainer):
    def __init__(self, child=None, *, wdclass="position_and_size", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)
        self.default_data_update("child_rect", mutable.Rect(0, 0, 0, 0))
    
    def draw(self, cr):
        if self._will_draw_child:
            self.draw_child(self._child_rect, cr, self._child)

    def recalc_function(self, rcd):
        self._child_rect = self.get_data("child_rect")
        self._will_draw_child = True
        if self._child is None:
            self._will_draw_child = False
        if (
            (self._child_rect.x > self._size.w) or 
            (self._child_rect.y > self._size.h) or 
            (self._child_rect.x + self._child_rect.w < 0) or 
            (self._child_rect.y + self._child_rect.h < 0)
           ):
            self._will_draw_child = False
        if self._child is not None:
            self._child.recalculate(self._child_rect.size(), self._position + self._child_rect.position(), rcd)


class AlignLeft(SingleContainer):
    def __init__(self, child=None, *, wdclass="align_left", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)

    def draw(self, cr):
        if self._will_draw_child:
            self.draw_child(self._child_rect, cr, self._child)
    
    def recalc_function(self, rcd):
        self._will_draw_child = True
        if self._child is None: 
            self._will_draw_child = False
            return
        size = self._child.get_required_size(rcd)
        w = size.w
        if w > self._size.w:
            w = self._size.w
        self._child_rect = mutable.Rect(0, 0, w, self._size.h)
        self._child.recalculate(self._child_rect.size(), self._position + self._child_rect.position(), rcd)


class AlignRight(SingleContainer):
    def __init__(self, child=None, *, wdclass="align_right", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)

    def draw(self, cr):
        if self._will_draw_child:
            self.draw_child(self._child_rect, cr, self._child)
    
    def recalc_function(self, rcd):
        self._will_draw_child = True
        if self._child is None: 
            self._will_draw_child = False
            return
        size = self._child.get_required_size(rcd)
        x = self._size.w-size.w
        if x < 0:
            x = 0
        self._child_rect = mutable.Rect(x, 0, self._size.w-x, self._size.h)
        self._child.recalculate(self._child_rect.size(), self._position + self._child_rect.position(), rcd)
        

class Clip(SingleContainer):
    def __init__(self, child=None, *, wdclass="clip", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)
    
    def draw(self, cr):
        if self._will_draw_child:
            cr.save()
            cr.rectangle(0, 0, self._size.w, self._size.h)
            cr.clip()
            self._child.draw(cr)
            cr.new_path()
            cr.restore()

    def recalc_function(self, rcd):
        self._will_draw_child = True
        if self._child is None:
            self._will_draw_child = False
        if self._child is not None:
            self._child.recalculate(self._size, self._position, rcd)


class TransparentContent(SingleContainer):
    def __init__(self, child=None, *, wdclass="transparent_content", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)
    
    def draw(self, cr):
        if self._will_draw_child:
            cr.push_group()
            self._child.draw(cr)
            cr.pop_group_to_source()
            cr.paint_with_alpha(self._alpha)

    def recalc_function(self, rcd):
        self._will_draw_child = True
        self._alpha = self.get_data("alpha")
        if self._child is None:
            self._will_draw_child = False
        if self._child is not None:
            self._child.recalculate(self._size, self._position, rcd)


class MinimumSize(SingleContainer):
    def __init__(self, child=None, *, wdclass="minimum_size", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)
        self.default_data_update("size", mutable.Size(0, 0))

    def get_required_size(self, rcd):
        min_dim = self.get_data("size")
        if self._child is not None:
            child_req_size = self._child.get_required_size(rcd)
        else:
            child_req_size = mutable.Size(0, 0)
        return mutable.Size(
            max(min_dim.w, child_req_size.w),
            max(min_dim.h, child_req_size.h)
          )


class MinimumSizeScaled(SingleContainer):
    def __init__(self, child=None, *, wdclass="minimum_size", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)
        self.default_data_update("size", mutable.Size(0, 0))

    def get_required_size(self, rcd):
        scale = rcd["scale"].value
        min_dim = self.get_data("size")
        if self._child is not None:
            child_req_size = self._child.get_required_size(rcd)
        else:
            child_req_size = mutable.Size(0, 0)
        return mutable.Size(
            max(math.floor(min_dim.w*scale), child_req_size.w),
            max(math.floor(min_dim.h*scale), child_req_size.h)
          )


class Squared(SingleContainer):
    def __init__(self, child=None, *, wdclass="squared", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)

    def recalc_function(self, rcd):

        squared_size = mutable.Size(
            min(self._size.w, self._size.h),
            min(self._size.w, self._size.h)
        )

        self._will_draw_child = True
        if self._child is None:
            self._will_draw_child = False
        if self._child is not None:
            self._child.recalculate(squared_size, self._position, rcd)

    def get_required_size(self, rcd):
        if self._child is not None:
            child_req_size = self._child.get_required_size(rcd)
        else:
            child_req_size = mutable.Size(0, 0)
        return mutable.Size(
            max(child_req_size.w, child_req_size.h),
            max(child_req_size.w, child_req_size.h)
          )


class ColoredRect(Widget):
    def __init__(self, *, wdclass="colored_rect", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
        self.default_data_update("color", mutable.Color(0.0, 0.0, 0.0, 0.0))

    def draw(self, cr):
        cr.set_source_rgba(self._color.r, self._color.g, self._color.b, self._color.a)
        cr.rectangle(0, 0, self._size.w, self._size.h)
        cr.fill()

    def recalc_function(self, rcd):
        self._color = self.get_data("color")


class ColoredCircle(Widget):
    def __init__(self, *, wdclass="colored_circle", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
        self.default_data_update("color", mutable.Color(0.0, 0.0, 0.0, 0.0))

    def draw(self, cr):
        cr.set_source_rgba(self._color.r, self._color.g, self._color.b, self._color.a)
        cr.arc(self._size.w/2, self._size.h/2, self._radius, 0, 2*math.pi)
        cr.fill()

    def recalc_function(self, rcd):
        self._color = self.get_data("color")
        if self._size.w < self._size.h:
            self._radius = self._size.w/2
        else:
            self._radius = self._size.h/2


class BorderedRectScaled(SingleContainer):
    def __init__(self, child=None, *, wdclass="bordered_rect", **kwargs):
        super().__init__(child, wdclass=wdclass, **kwargs)
        self.default_data_update("color", mutable.Color(0.0, 0.0, 0.0, 0.0))
        self.default_data_update("line_thickness", mutable.Mutable(1))

    def draw(self, cr):
        cr.set_source_rgba(self._color.r, self._color.g, self._color.b, self._color.a)
        cr.set_line_width(self._line_thickness)
        cr.rectangle(
            0+self._line_thickness/2, 
            0+self._line_thickness/2, 
            self._size.w-self._line_thickness, 
            self._size.h-self._line_thickness
          )
        cr.stroke()
        if self._will_draw_child:
            self.draw_child(self._child_rect, cr, self._child)

    def recalc_function(self, rcd):
        self._color = self.get_data("color")
        line_thickness = self.get_data("line_thickness").value
        scale = rcd["scale"].value
        self._line_thickness = math.floor(line_thickness*scale)
        if self._line_thickness == 0 and line_thickness*scale > 0:
            self._line_thickness = 1
        
        self._will_draw_child = True
        if self._child is None:
            self._will_draw_child = False
        if self._will_draw_child:
            self._child_rect = mutable.Rect(
                self._line_thickness,
                self._line_thickness,
                self._size.w - 2*self._line_thickness,
                self._size.h - 2*self._line_thickness,
              )
        if self._child is not None:
            self._child.recalculate(self._child_rect.size(), self._position + self._child_rect.position(), rcd)

    def get_required_size(self, rcd):
        unscaled_line_thickness = self.get_data("line_thickness").value
        scale = rcd["scale"].value
        line_thickness = math.floor(unscaled_line_thickness*scale)
        if line_thickness == 0 and unscaled_line_thickness*scale > 0:
            line_thickness = 1

        own_requirement = mutable.Size(2*unscaled_line_thickness, 2*unscaled_line_thickness)
        if self._child is None:
            return own_requirement
        child_reqsize = self._child.get_required_size(rcd)
        return mutable.Size(own_requirement.w + child_reqsize.w, own_requirement.h + child_reqsize.h)
        

class Label(Widget):
    def __init__(self, *, wdclass="label", **kwargs):
        super().__init__(wdclass=wdclass, **kwargs)
        self.default_data_update("color", mutable.Color(0.0, 0.0, 0.0, 0.0))
        self.default_data_update("font_size", mutable.Mutable(8))
        self.default_data_update("font_face", "Sans")
        self.default_data_update("text", mutable.Mutable(""))

    def draw(self, cr):
        cr.set_font_size(self._font_size*self._scale)
        cr.select_font_face(self._font_face)
        cr.set_source_rgba(self._color.r, self._color.g, self._color.b, self._color.a)
        cr.move_to(0, cr.text_extents("WMyg").height)
        cr.show_text(self._text)

    def recalc_function(self, rcd):
        self._color = self.get_data("color")
        self._font_size = self.get_data("font_size").value
        self._font_face = self.get_data("font_face")
        self._text = self.get_data("text").value
        self._scale = rcd["scale"].value

    def get_required_size(self, rcd):
        cr = scale = rcd["cr"]
        text = self.get_data("text").value
        font_size = self.get_data("font_size").value
        font_face = self.get_data("font_face")
        scale = scale = rcd["scale"].value
        
        cr.set_font_size(font_size*scale)
        cr.select_font_face(font_face)
        text_extents = cr.text_extents(text)
        text_extents2 = cr.text_extents("WMyg") # some simple solution, maybe not the most compatible
        
        return mutable.Size(
            text_extents.x_advance, 
            2*text_extents2.height + text_extents2.y_bearing
          )

# for debugging
class RedRect(Widget):
    def draw(self, cr):
        cr.set_source_rgba(0.7, 0.2, 0.0, 0.8)
        cr.rectangle(0, 0, self._size.w, self._size.h)
        cr.fill()

# for debugging
class GreenRect(Widget):
    def draw(self, cr):
        cr.set_source_rgba(0.2, 0.7, 0.0, 0.8)
        cr.rectangle(0, 0, self._size.w, self._size.h)
        cr.fill()

# for debugging
class BlueRect(Widget):
    def draw(self, cr):
        cr.set_source_rgba(0.2, 0.2, 0.7, 0.8)
        cr.rectangle(0, 0, self._size.w, self._size.h)
        cr.fill()

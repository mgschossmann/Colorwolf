from common import mutable

class Widget():
    def __init__(self, *, wdclass="", **kwargs):
        self._datasource = None
        self._default_data = {}
        self._size = mutable.Size(0, 0)
        self._wdclass = wdclass

    def default_data_update(self, key, value):
        self._default_data.update({self._wdclass + "." + key: value})

    def get_data(self, key):
        dictkey = self._wdclass + "." + key
        if self._datasource is not None:
            if dictkey in self._datasource._dsinfo.keys():
                attr_key = self._datasource._dsinfo[dictkey]
                return self._datasource.__getattribute__(attr_key)
        if dictkey in self._default_data.keys():
            return self._default_data[dictkey]
        raise KeyError ("No such property found: " + dictkey)

    def get_recalc_data(self, rcd, key):
        dictkey = self._wdclass + "." + key
        if dictkey in rcd.keys():
            return rcd[dictkey]
        else:
            raise KeyError ("No such property found: " + dictkey)

    def draw(self, cr):
        pass

    def draw_child(self, rect, cr, child):
        cr.save()
        matrix = cr.get_matrix()
        cr.translate(rect.x, rect.y)
        child.draw(cr)
        cr.set_matrix(matrix)
        cr.restore()

    def get_required_size(self, rcd):
        return mutable.Size(0, 0)

    def recalculate(self, s, p, rcd): # s is of type mutable.Size   rcd is recalculate_data, passed through
        self._size = s
        self._position = p
        self.recalc_function(rcd)

    def recalc_function(self, rcd):
        pass

    def rebuild(self, new_datasource):
        self._datasource = new_datasource

    def propagate_event(self, event):
        pos = mutable.Position(event.x, event.y) - self._position
        if (
            pos.x >= 0 and pos.x < self._size.w and 
            pos.y >= 0 and pos.y < self._size.h
           ):
            return self.handle_event(event, pos)
        else:
            return False

    def handle_event(self, event, relpos):
        return False

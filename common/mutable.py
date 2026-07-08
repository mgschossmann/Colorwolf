class Rect():
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    @staticmethod
    def from_pos_and_size(p, s):
        return Rect(p.x, p.y, s.w, s.h)

    def position(self):
        return Position(self.x, self.y)
    
    def size(self):
        return Size(self.w, self.h)

    def contains(self, pos):
        if (
            pos.x >= self.x and pos.x < self.x + self.w and 
            pos.y >= self.y and pos.y < self.y + self.h
           ):
            return True
        else:
            return False

    def clone(self):
        return Rect(self.x, self.y, self.w, self.h)

class Size():
    def __init__(self, w, h):
        self.w = w
        self.h = h

    def clone(self):
        return Size(self.w, self.h)

class Position():
    def __init__(self, x, y):
        self.x = x
        self.y = y
    
    def __add__(self, other):
        return Position(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other):
        return Position(self.x - other.x, self.y - other.y)
    
    def __mul__(self, other):
        return Position(self.x * other, self.y * other)

    def __truediv__(self, other):
        return Position(self.x / other, self.y / other)

    def clone(self):
        return Position(self.x, self.y)

class Padding():
    def __init__(self, left, right, top, bottom):
        self.left = left
        self.right = right
        self.top = top
        self.bottom = bottom

    def clone(self):
        return Padding(self.left, self.right, self.top, self.bottom)

class Color():
    def __init__(self, red, green, blue, alpha):
        self.r = red
        self.g = green
        self.b = blue
        self.a = alpha

    def clone(self):
        return Color(self.r, self.g, self.b, self.a)

class Mutable():
    def __init__(self, value):
        self.value = value

    def clone(self):
        return Mutable(self.value)

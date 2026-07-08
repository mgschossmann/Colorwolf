import sys
import traceback

ansi_start_red_bold = "\x1b[1;31m"
ansi_start_green = "\x1b[32m"
ansi_end_color = "\x1b[0m"
def ansi_red_bold(text):
    return ansi_start_red_bold + str(text) + ansi_end_color
def ansi_green(text):
    return ansi_start_green + str(text) + ansi_end_color

def print_bold_red(text):
    return ansi_start_red_bold + text + ansi_end_color

def print_green(text):
    return ansi_start_green + text + ansi_end_color

def hsv_to_rgb(hue, saturation, value):
    hue_divided = (hue % 360) / 60
    r = hue_divided % 1

    if hue_divided < 1:
        red, green, blue = 1.0,  r , 0.0
    elif hue_divided < 2:
        red, green, blue = 1-r, 1.0, 0.0
    elif hue_divided < 3:
        red, green, blue = 0.0, 1.0,   r
    elif hue_divided < 4:
        red, green, blue = 0.0, 1-r, 1.0 
    elif hue_divided < 5:
        red, green, blue =   r, 0.0, 1.0 
    elif hue_divided < 6:
        red, green, blue = 1.0, 0.0, 1-r
    else: # modulo does not always work perfectly with floats
        red, green, blue = 1.0,  r , 0.0

    red, green, blue = red*saturation, green*saturation, blue*saturation
    red, green, blue = red+(1-saturation), green+(1-saturation), blue+(1-saturation)
    red, green, blue = red*value, green*value, blue*value

    return red, green, blue

def rgb_to_hsv(red, green, blue, preferred_hue=0, preferred_saturation=0):
        value = max(red, green, blue)
        hue = preferred_hue
        saturation = preferred_saturation

        if value <= 0:
            value = min(red, green, blue)

        if value != 0:
            red, green, blue = red/value, green/value, blue/value

            maximum = max(red, green, blue)
            minimum = min(red, green, blue)

            saturation = maximum - minimum

            if saturation != 0:
                red, green, blue = red-minimum, green-minimum, blue-minimum
                if red == max(red, green, blue):
                    hue = 0
                    hue -= 60* (blue/red)
                    hue += 60* (green/red)
                if green == max(red, green, blue):
                    hue = 120
                    hue -= 60* (red/green)
                    hue += 60* (blue/green)
                if blue == max(red, green, blue):
                    hue = 240
                    hue -= 60* (green/blue)
                    hue += 60* (red/blue)
                
                hue %= 360
                if hue == 360:
                    hue = 0

        return hue, saturation, value

def nanoseconds_to_human_readable(nanoseconds, precision=3):
    if nanoseconds < 1000**1:
        unit = "ns"
        divisor = 1000**0
    elif nanoseconds < 1000**2:
        unit = "us"
        divisor = 1000**1
    elif nanoseconds < 1000**3:
        unit = "ms"
        divisor = 1000**2
    else:
        unit = "s"
        divisor = 1000**3
    
    fraction = nanoseconds/divisor
    
    return f"{fraction: >#{precision+4+3}.{precision}f} {unit}".lstrip().rjust(precision+6+3, "\u2007")

def print_error_message(prefix):
    sys.stderr.write(ansi_start_red_bold)
    print(prefix, file=sys.stderr)
    traceback.print_exc(file=sys.stderr)
    print("\n\n", file=sys.stderr)
    sys.stderr.write(ansi_end_color)
    sys.stderr.flush()


_trace_level = 0



class PrintException:
    def __init__(self, prefix):
        self.prefix = prefix

    def __enter__(self):
        pass

    def __exit__(self, exc_type, exc_val, traceback):
        if exc_val is not None:
            if exc_type is KeyboardInterrupt:
                return False
            else:
                print_error_message(self.prefix)
                return True


def trace(func):
    def new_func(*args, **kwargs):
        global _trace_level
        print("| "*_trace_level + "calling", func.__qualname__, f"({args})")
        _trace_level += 1
        rVal = func(*args, **kwargs)
        _trace_level -= 1
        print("| "*_trace_level + "->", rVal)
        return rVal
    return new_func

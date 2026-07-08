import evdev

def abs_code_to_name(abs_code):
    if abs_code in evdev.ecodes.ABS:
        abs_name = evdev.ecodes.ABS[abs_code]
        if isinstance(abs_name, list):
            abs_name = "/".join(abs_name)
    else:
        abs_name = str(abs_code)

    return abs_name

def key_code_to_name(key_code):
    if key_code in evdev.ecodes.KEY:
        key_name = evdev.ecodes.KEY[key_code]
    elif key_code in evdev.ecodes.BTN:
        key_name = evdev.ecodes.BTN[key_code]
    else:
        key_name = str(key_code)

    if isinstance(key_name, list):
        key_name = "/".join(key_name)

    return key_name

def sw_code_to_name(sw_code):
    if sw_code in evdev.ecodes.SW:
        sw_name = evdev.ecodes.SW[sw_code]
        if isinstance(sw_name, list):
            sw_name = "/".join(sw_name)
    else:
        sw_name = str(sw_code)

    return sw_name + " (switch)"

def key_sw_code_to_name(code, is_switch):
    if is_switch:
        return sw_code_to_name(code)
    else:
        return key_code_to_name(code)


def get_normalized_axis_value(absinfo):
    if absinfo.min <= 0 and absinfo.max > 0:
        divisor = max(-absinfo.min, absinfo.max)
        return absinfo.value / divisor
    elif absinfo.min > 0 and absinfo.min < absinfo.max:
        divisor = absinfo.max - absinfo.min
        return (absinfo.value - absinfo.min) / divisor
    else:
        return 0.0


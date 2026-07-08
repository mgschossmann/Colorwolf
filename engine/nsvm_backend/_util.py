def deduce_length(values, *, initial=1):
    length = initial
    
    for value in values:
        if value.length == 1:
            continue

        if value.length != length:
            if length == 1:
                length = value.length
            else:
                raise RuntimeError("Attemted to deduct length from incompatible set of lengths.")

    return length

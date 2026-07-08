#!/usr/bin/env python3

import sys
import pyDMX
import time

def main():
    dmxt = pyDMX.DMXTransmitter()
    i = 255
    last = time.time()
    while True:
        i = i^255
        dmxt.setChannel(1, i)
        dmxt.sendData()
        t = time.time()
        print(t-last)
        last = t


if __name__ == "__main__":
    sys.exit(main())
else:
    raise NotImplementedError("not a module")

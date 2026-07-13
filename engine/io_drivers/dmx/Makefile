CFLAGS += -Wall -Wextra

.PHONY: clean

DMXtransmitter.so: DMXtransmitter.c
	gcc -fpic $(CFLAGS) DMXtransmitter.c -o DMXtransmitter.so -shared -lftdi1

clean:
	rm DMXtransmitter.so

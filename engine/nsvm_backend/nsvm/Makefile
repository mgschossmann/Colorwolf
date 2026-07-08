HEADERS := nsvm.h implementations.h opcodes.h random_sequence.h color_conversions.h 

.PHONY: clean all debug

all: CFLAGS += -O2
all: libnsvm.so

debug: CFLAGS += -g
debug: libnsvm.so

asan: CFLAGS += -g -fsanitize=address -shared-libasan
asan: libnsvm.so

libnsvm.so: nsvm.c implementations.c $(HEADERS)
	$(CC) -std=c2x -Wconversion -Wall -Wextra -Wpedantic -fPIC $(CFLAGS) nsvm.c implementations.c random_sequence.c -shared -lm -o libnsvm.so

clean:
	rm -f libnsvm.so

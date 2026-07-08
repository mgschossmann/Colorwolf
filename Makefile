.PHONY: all

all:
	make -C engine/nsvm_backend/nsvm
	make -C engine/io_drivers/dmx

clean:
	make -C engine/nsvm_backend/nsvm clean
	make -C engine/io_drivers/dmx clean

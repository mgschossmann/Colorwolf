#define _DEFAULT_SOURCE
#include <stdlib.h>

#include "random_sequence.h"

#define PRNG_STATE_LENGTH   32

static unsigned int seed_to_uint32_t(int64_t seed) {
    // compress input bits into a 32 bit seed (as used by srandom_r)
    union {
        struct {
            // order might be inverted on big endian machines, but we do not care
            uint32_t low_bits;
            uint32_t high_bits;
        };
        int64_t input_value;
    } bit_reinterpreter;
    bit_reinterpreter.input_value = seed;
    return bit_reinterpreter.low_bits ^ bit_reinterpreter.high_bits;
}

void generate_random_sequence(int64_t seed, double* dst_buf, size_t count) {
    struct random_data random_data = {0};
    char state_buf[PRNG_STATE_LENGTH];

    unsigned int seed_32_bit = seed_to_uint32_t(seed);

    initstate_r(seed_32_bit, state_buf, PRNG_STATE_LENGTH, &random_data);

    for (size_t i=0; i < count; ++i) {
        int32_t random_result = 0;
        random_r(&random_data, &random_result);
        double result = (double)random_result / ((uint64_t)RAND_MAX+1);
        *dst_buf = result;
        dst_buf += 1;
    }
}

void generate_random_permutation(int64_t seed, int64_t* dst_buf, size_t count, int64_t real_count) {
    // performs Fisher-Yates shuffle, as outlined in https://en.wikipedia.org/w/index.php?title=Random_permutation&oldid=1284410317

    if (real_count < 0) {
        real_count = 0;
    }

    size_t real_count_unsigned = (size_t)real_count;

    if (real_count_unsigned > count) {
        real_count_unsigned = count;
    }

    struct random_data random_data = {0};
    char state_buf[PRNG_STATE_LENGTH];

    unsigned int seed_32_bit = seed_to_uint32_t(seed);

    initstate_r(seed_32_bit, state_buf, PRNG_STATE_LENGTH, &random_data);

    for (int64_t i=0; (size_t)i < count; ++i) {
        dst_buf[i] = i;
    }

    for (size_t i=0; i + 1 < real_count_unsigned; ++i) {
        int32_t random_result = 0;
        random_r(&random_data, &random_result);
        size_t offset = (size_t)random_result % (real_count_unsigned - i);
        size_t j = i+offset;
        int64_t tmp = dst_buf[j];
        dst_buf[j] = dst_buf[i];
        dst_buf[i] = tmp;
    }
}


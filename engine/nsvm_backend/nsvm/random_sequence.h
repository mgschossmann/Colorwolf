#ifndef NSVM_RANDOM_SEQUENCE_H_INCLUDED
#define NSVM_RANDOM_SEQUENCE_H_INCLUDED

#include <stdint.h>

void generate_random_sequence(int64_t seed, double* dst_buf, size_t count);

void generate_random_permutation(int64_t seed, int64_t* dst_buf, size_t count, int64_t real_count);

#endif //NSVM_RANDOM_SEQUENCE_H_INCLUDED

#ifndef NSVM_H_INCLUDED
#define NSVM_H_INCLUDED

#include <stdint.h>
#include <stdbool.h>

#include "opcodes.h"

#define NSVM_INT        int64_t
#define NSVM_DOUBLE     double

#define ACTIVATION_MODE_INT             0
#define ACTIVATION_MODE_DOUBLE           1
#define ACTIVATION_MODE_NEGATED         2

#define ACTIVATION_MODE_ALWAYS          0
#define ACTIVATION_MODE_EQUAL           4
#define ACTIVATION_MODE_LESS            8
#define ACTIVATION_MODE_LESS_EQUAL      (ACTIVATION_MODE_EQUAL | ACTIVATION_MODE_LESS)

#define ACTIVATION_MODE_NEVER           (ACTIVATION_MODE_ALWAYS | ACTIVATION_MODE_NEGATED)
#define ACTIVATION_MODE_NOT_EQUAL       (ACTIVATION_MODE_EQUAL | ACTIVATION_MODE_NEGATED)
#define ACTIVATION_MODE_GREATER_EQUAL   (ACTIVATION_MODE_LESS | ACTIVATION_MODE_NEGATED)
#define ACTIVATION_MODE_GREATER         (ACTIVATION_MODE_LESS_EQUAL | ACTIVATION_MODE_NEGATED)

#define ACTIVATION_MODE_TYPE_MASK       1
#define ACTIVATION_MODE_RAWOP_MASK      (8 | 4)
#define ACTIVATION_MODE_OPNEG_MASK      (8 | 4 | 2)


struct operation {
    // bits 31..3:  opcode
    // bit     0:   increment_src_index1
    // bit     1:   increment_src_index2
    // bit     2:   increment_aux_index3
    uint32_t opcode_and_increment;

    uint32_t length;
    uint32_t dst_index;
    uint32_t src_index1;
    union {
        struct {
            uint32_t src_index2;
            union {
                uint32_t aux_index;
                uint32_t aux_length;
            };
        };
        NSVM_INT int_imm;
        NSVM_DOUBLE double_imm;
    };
};


#define NSVM_OPERATION_OPCODE(operation) (((operation)->opcode_and_increment) >> 3)

#define NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation) (!!(((operation)->opcode_and_increment) & 1))
#define NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation) (!!(((operation)->opcode_and_increment) & 2))
#define NSVM_OPERATION_INCREMENTS_AUX_INDEX(operation) (!!(((operation)->opcode_and_increment) & 4))

struct direct_buffers {
    NSVM_INT* int_buffer;
    NSVM_DOUBLE* double_buffer;
};

struct indexed_buffers {
    NSVM_INT* int_buffer;
    NSVM_DOUBLE* double_buffer;
    uint32_t* int_bases;
    uint32_t* double_bases;
};

struct active_buffers {
    struct direct_buffers* working_buffers;
    struct indexed_buffers* variable_buffers;
    struct direct_buffers* constant_buffers;
    struct indexed_buffers* storage_buffers;
    struct indexed_buffers* feedback_buffers;
    uint32_t current_extent;    // used to limit valid element access indices
};

struct step_information {
    struct operation* program;
    size_t program_length;
    struct direct_buffers* constant_buffers;
    struct indexed_buffers* storage_buffers;
    struct indexed_buffers* feedback_buffers;
    union {
        NSVM_INT comparison_value_int;
        NSVM_DOUBLE comparison_value_double;
    };
    uint32_t activation_variable_index;
    uint32_t activation_variable_offset;
    uint8_t activation_mode;
};

struct pipeline_information {
    struct step_information* steps;
    size_t num_steps;
    struct direct_buffers* working_buffers;
    struct indexed_buffers* variable_buffers;
};

void execute_program(struct active_buffers* buffers, struct operation* program, size_t program_length);
void execute_step(struct direct_buffers* working_buffers, struct indexed_buffers* variable_buffers, struct step_information* step);
void execute_pipeline(struct pipeline_information* pipeline);

bool compare_int_arrays(struct indexed_buffers* first, struct indexed_buffers* second, uint32_t first_index, uint32_t second_index, uint32_t length);
bool compare_double_arrays(struct indexed_buffers* first, struct indexed_buffers* second, uint32_t first_index, uint32_t second_index, uint32_t length);

void load_int_bytes(struct indexed_buffers* buffers,  uint32_t index, unsigned char* result, uint32_t length);
void load_double_bytes(struct indexed_buffers* buffers,  uint32_t index, unsigned char* result, uint32_t length);
void store_int_bytes(struct indexed_buffers* buffers,  uint32_t index, unsigned char* result, uint32_t length);
void store_double_bytes(struct indexed_buffers* buffers,  uint32_t index, unsigned char* result, uint32_t length);

void copy_buffers(struct indexed_buffers* dst, struct indexed_buffers* src, uint32_t int_buffer_size, uint32_t double_buffer_size);

#endif // NSVM_H_INCLUDED

#include <stdlib.h>

#include "implementations.h"
#include "random_sequence.h"
#include "color_conversions.h"


void execute_set_extent(struct active_buffers* buffers, struct operation* operation) {
    buffers->current_extent = operation->length;
}

void execute_basic_operation_dddd(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_DDDD op) {
    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    size_t src_index3 = operation->aux_index;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE src1 = buffers->working_buffers->double_buffer[src_index1];
        NSVM_DOUBLE src2 = buffers->working_buffers->double_buffer[src_index2];
        NSVM_DOUBLE src3 = buffers->working_buffers->double_buffer[src_index3];
        NSVM_DOUBLE result = op(src1, src2, src3);
        buffers->working_buffers->double_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        src_index3 += NSVM_OPERATION_INCREMENTS_AUX_INDEX(operation);
        dst_index += 1;
    }
}

void execute_basic_operation_ddd(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_DDD op) {
    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE src1 = buffers->working_buffers->double_buffer[src_index1];
        NSVM_DOUBLE src2 = buffers->working_buffers->double_buffer[src_index2];
        NSVM_DOUBLE result = op(src1, src2);
        buffers->working_buffers->double_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_basic_operation_idd(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_IDD op) {
    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE src1 = buffers->working_buffers->double_buffer[src_index1];
        NSVM_DOUBLE src2 = buffers->working_buffers->double_buffer[src_index2];
        NSVM_INT result = op(src1, src2);
        buffers->working_buffers->int_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_basic_operation_iii(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_III op) {
    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src1 = buffers->working_buffers->int_buffer[src_index1];
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];
        NSVM_INT result = op(src1, src2);
        buffers->working_buffers->int_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_basic_operation_dd(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_DD op) {
    size_t src_index1 = operation->src_index1;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE src1 = buffers->working_buffers->double_buffer[src_index1];
        NSVM_DOUBLE result = op(src1);
        buffers->working_buffers->double_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        dst_index += 1;
    }
}

void execute_basic_operation_di(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_DI op) {
    size_t src_index1 = operation->src_index1;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src1 = buffers->working_buffers->int_buffer[src_index1];
        NSVM_DOUBLE result = op(src1);
        buffers->working_buffers->double_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        dst_index += 1;
    }
}

void execute_basic_operation_id(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_ID op) {
    size_t src_index1 = operation->src_index1;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE src1 = buffers->working_buffers->double_buffer[src_index1];
        NSVM_INT result = op(src1);
        buffers->working_buffers->int_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        dst_index += 1;
    }
}

void execute_basic_operation_ii(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_II op) {
    size_t src_index1 = operation->src_index1;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src1 = buffers->working_buffers->int_buffer[src_index1];
        NSVM_INT result = op(src1);
        buffers->working_buffers->int_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        dst_index += 1;
    }
}

void execute_single_int_constant(struct active_buffers* buffers, struct operation* operation) {
    size_t dst_index = operation->dst_index;
    NSVM_INT result = operation->int_imm;
    for (size_t i=0; i < operation->length; ++i) {
        buffers->working_buffers->int_buffer[dst_index] = result;
        dst_index += 1;
    }
}

void execute_single_double_constant(struct active_buffers* buffers, struct operation* operation) {
    size_t dst_index = operation->dst_index;
    NSVM_DOUBLE result = operation->double_imm;
    for (size_t i=0; i < operation->length; ++i) {
        buffers->working_buffers->double_buffer[dst_index] = result;
        dst_index += 1;
    }
}

void execute_read_int_variable(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->variable_buffers->int_bases[allocation_index];
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT result = buffers->variable_buffers->int_buffer[base+src_index2];
        buffers->working_buffers->int_buffer[dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_read_double_variable(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->variable_buffers->double_bases[allocation_index];
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE result = buffers->variable_buffers->double_buffer[base+src_index2];
        buffers->working_buffers->double_buffer[dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_write_int_variable(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->variable_buffers->int_bases[allocation_index];
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT result = buffers->working_buffers->int_buffer[src_index2];
        buffers->variable_buffers->int_buffer[base+dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_write_double_variable(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->variable_buffers->double_bases[allocation_index];
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE result = buffers->working_buffers->double_buffer[src_index2];
        buffers->variable_buffers->double_buffer[base+dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_read_int_variable_element(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->variable_buffers->int_bases[allocation_index];
    size_t extent = buffers->current_extent;

    size_t src_index2 = operation->src_index2;
    size_t src_index3 = operation->aux_index;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];
        NSVM_INT result;

        if (src2 >= 0 && (size_t)src2 < extent) {
            if (NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation)) {
                result = buffers->variable_buffers->int_buffer[base+(size_t)src2];
            } else {
                result = buffers->variable_buffers->int_buffer[base];
            }
        } else { // fallback value (provided in the 3rd argument)
            result = buffers->working_buffers->int_buffer[src_index3];
        }

        buffers->working_buffers->int_buffer[dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        src_index3 += NSVM_OPERATION_INCREMENTS_AUX_INDEX(operation);
        dst_index += 1;
    }
}

void execute_read_double_variable_element(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->variable_buffers->double_bases[allocation_index];
    size_t extent = buffers->current_extent;

    size_t src_index2 = operation->src_index2;
    size_t src_index3 = operation->aux_index;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];
        NSVM_DOUBLE result;

        if (src2 >= 0 && (size_t)src2 < extent) {
            if (NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation)) {
                result = buffers->variable_buffers->double_buffer[base+(size_t)src2];
            } else {
                result = buffers->variable_buffers->double_buffer[base];
            }
        } else { // fallback value (provided in the 3rd argument)
            result = buffers->working_buffers->double_buffer[src_index3];
        }

        buffers->working_buffers->double_buffer[dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        src_index3 += NSVM_OPERATION_INCREMENTS_AUX_INDEX(operation);
        dst_index += 1;
    }
}

/*
    dst_index: variable allocation index
    src_index1: value array
    src_index2: index array
 */
void execute_write_int_variable_element(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->dst_index;
    size_t base = buffers->variable_buffers->int_bases[allocation_index];
    size_t extent = buffers->current_extent;

    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];

        if (src2 >= 0 && (size_t)src2 < extent) {
            NSVM_INT result = buffers->working_buffers->int_buffer[src_index1];
            buffers->variable_buffers->int_buffer[base+(size_t)src2] = result;
        }

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
    }
}

/*
    dst_index: variable allocation index
    src_index1: value array
    src_index2: index array
 */
void execute_write_double_variable_element(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->dst_index;
    size_t base = buffers->variable_buffers->double_bases[allocation_index];
    size_t extent = buffers->current_extent;

    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];

        if (src2 >= 0 && (size_t)src2 < extent) {
            NSVM_DOUBLE result = buffers->working_buffers->double_buffer[src_index1];
            buffers->variable_buffers->double_buffer[base+(size_t)src2] = result;
        }

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
    }
}

/*
    src_index1: source array
    src_index2: index array
    aux_index: fallback value
    dst_index: output array
    length: length of index array, fallback value array and output array
    extent: length of source array
 */
void execute_read_int_array_element(struct active_buffers* buffers, struct operation* operation) {
    size_t base = operation->src_index1;
    size_t extent = buffers->current_extent;

    size_t src_index2 = operation->src_index2;
    size_t src_index3 = operation->aux_index;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];
        NSVM_INT result;

        if (src2 >= 0 && (size_t)src2 < extent) {
            if (NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation)) {
                result = buffers->working_buffers->int_buffer[base+(size_t)src2];
            } else {
                result = buffers->working_buffers->int_buffer[base];
            }
        } else { // fallback value (provided in the 3rd argument)
            result = buffers->working_buffers->int_buffer[src_index3];
        }

        buffers->working_buffers->int_buffer[dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        src_index3 += NSVM_OPERATION_INCREMENTS_AUX_INDEX(operation);
        dst_index += 1;
    }
}

/*
    src_index1: source array
    src_index2: index array
    aux_index: fallback value
    dst_index: output array
    length: length of index array, fallback value array and output array
    extent: length of source array
 */
void execute_read_double_array_element(struct active_buffers* buffers, struct operation* operation) {
    size_t base = operation->src_index1;
    size_t extent = buffers->current_extent;

    size_t src_index2 = operation->src_index2;
    size_t src_index3 = operation->aux_index;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];
        NSVM_DOUBLE result;

        if (src2 >= 0 && (size_t)src2 < extent) {
            if (NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation)) {
                result = buffers->working_buffers->double_buffer[base+(size_t)src2];
            } else {
                result = buffers->working_buffers->double_buffer[base];
            }
        } else { // fallback value (provided in the 3rd argument)
            result = buffers->working_buffers->double_buffer[src_index3];
        }

        buffers->working_buffers->double_buffer[dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        src_index3 += NSVM_OPERATION_INCREMENTS_AUX_INDEX(operation);
        dst_index += 1;
    }
}

/*
    dst_index: output array
    src_index1: replacement value array
    src_index2: index array
    aux_index: input array
    extent: size of input array and output array
 */
void execute_replace_int_array_element(struct active_buffers* buffers, struct operation* operation) {
    size_t output_base = operation->dst_index;
    size_t input_base = operation->aux_index;
    size_t extent = buffers->current_extent;

    // copy input to output
    if NSVM_OPERATION_INCREMENTS_AUX_INDEX(operation) {
        for (size_t i=0; i < extent; ++i) {
            buffers->working_buffers->int_buffer[output_base+i] = buffers->working_buffers->int_buffer[input_base+i];
        }
    } else {
        for (size_t i=0; i < extent; ++i) {
            buffers->working_buffers->int_buffer[output_base+i] = buffers->working_buffers->int_buffer[input_base];
        }
    }

    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];

        if (src2 >= 0 && (size_t)src2 < extent) {
            NSVM_INT result = buffers->working_buffers->int_buffer[src_index1];
            buffers->working_buffers->int_buffer[output_base+(size_t)src2] = result;
        }

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
    }
}

/*
    dst_index: output array
    src_index1: replacement value array
    src_index2: index array
    aux_index: input array
    extent: size of input array and output array
 */
void execute_replace_double_array_element(struct active_buffers* buffers, struct operation* operation) {
    size_t output_base = operation->dst_index;
    size_t input_base = operation->aux_index;
    size_t extent = buffers->current_extent;

    // copy input to output
    if NSVM_OPERATION_INCREMENTS_AUX_INDEX(operation) {
        for (size_t i=0; i < extent; ++i) {
            buffers->working_buffers->double_buffer[output_base+i] = buffers->working_buffers->double_buffer[input_base+i];
        }
    } else {
        for (size_t i=0; i < extent; ++i) {
            buffers->working_buffers->double_buffer[output_base+i] = buffers->working_buffers->double_buffer[input_base];
        }
    }

    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];

        if (src2 >= 0 && (size_t)src2 < extent) {
            NSVM_DOUBLE result = buffers->working_buffers->double_buffer[src_index1];
            buffers->working_buffers->double_buffer[output_base+(size_t)src2] = result;
        }

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
    }
}


void execute_read_int_storage(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->storage_buffers->int_bases[allocation_index];
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT result = buffers->storage_buffers->int_buffer[base+src_index2];
        buffers->working_buffers->int_buffer[dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_read_double_storage(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->storage_buffers->double_bases[allocation_index];
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE result = buffers->storage_buffers->double_buffer[base+src_index2];
        buffers->working_buffers->double_buffer[dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_write_int_storage(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->storage_buffers->int_bases[allocation_index];
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT result = buffers->working_buffers->int_buffer[src_index2];
        buffers->storage_buffers->int_buffer[base+dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_write_double_storage(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->storage_buffers->double_bases[allocation_index];
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE result = buffers->working_buffers->double_buffer[src_index2];
        buffers->storage_buffers->double_buffer[base+dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_read_int_constant(struct active_buffers* buffers, struct operation* operation) {
    size_t src_index1 = operation->src_index1;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT result = buffers->constant_buffers->int_buffer[src_index1];
        buffers->working_buffers->int_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        dst_index += 1;
    }
}

void execute_read_double_constant(struct active_buffers* buffers, struct operation* operation) {
    size_t src_index1 = operation->src_index1;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE result = buffers->constant_buffers->double_buffer[src_index1];
        buffers->working_buffers->double_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        dst_index += 1;
    }
}

void execute_write_int_feedback(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->feedback_buffers->int_bases[allocation_index];
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT result = buffers->working_buffers->int_buffer[src_index2];
        buffers->feedback_buffers->int_buffer[base+dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_write_double_feedback(struct active_buffers* buffers, struct operation* operation) {
    size_t allocation_index = operation->src_index1;
    size_t base = buffers->feedback_buffers->double_bases[allocation_index];
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE result = buffers->working_buffers->double_buffer[src_index2];
        buffers->feedback_buffers->double_buffer[base+dst_index] = result;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}


void execute_concatenate_int(struct active_buffers* buffers, struct operation* operation) {
    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src1 = buffers->working_buffers->int_buffer[src_index1];
        buffers->working_buffers->int_buffer[dst_index] = src1;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        dst_index += 1;
    }
    for (size_t i=0; i < operation->aux_length; ++i) {
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];
        buffers->working_buffers->int_buffer[dst_index] = src2;

        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_concatenate_double(struct active_buffers* buffers, struct operation* operation) {
    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE src1 = buffers->working_buffers->double_buffer[src_index1];
        buffers->working_buffers->double_buffer[dst_index] = src1;
        //printf("copy (1) from %zu into %zu\n", src_index1, dst_index);
        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        dst_index += 1;

    }
    for (size_t i=0; i < operation->aux_length; ++i) {
        NSVM_DOUBLE src2 = buffers->working_buffers->double_buffer[src_index2];
        buffers->working_buffers->double_buffer[dst_index] = src2;
        //printf("copy (2) from %zu into %zu\n", src_index2, dst_index);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        dst_index += 1;
    }
}

void execute_repeat_int(struct active_buffers* buffers, struct operation* operation) {
    size_t dst_index = operation->dst_index;
    for (size_t j=0; j < operation->aux_length; ++j) {
        size_t src_index1 = operation->src_index1;
        for (size_t i=0; i < operation->length; ++i) {
            NSVM_INT src1 = buffers->working_buffers->int_buffer[src_index1];
            buffers->working_buffers->int_buffer[dst_index] = src1;
            dst_index += 1;
            src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        }
    }
}

void execute_repeat_double(struct active_buffers* buffers, struct operation* operation) {
    size_t dst_index = operation->dst_index;
    for (size_t j=0; j < operation->aux_length; ++j) {
        size_t src_index1 = operation->src_index1;
        for (size_t i=0; i < operation->length; ++i) {
            NSVM_DOUBLE src1 = buffers->working_buffers->double_buffer[src_index1];
            buffers->working_buffers->double_buffer[dst_index] = src1;
            dst_index += 1;
            src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        }
    }
}

void execute_repeat_single_int(struct active_buffers* buffers, struct operation* operation) {
    size_t src_index1 = operation->src_index1;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src1 = buffers->working_buffers->int_buffer[src_index1];
        for (size_t j=0; j < operation->aux_length; ++j) {
            buffers->working_buffers->int_buffer[dst_index] = src1;
            dst_index += 1;
        }
        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
    }
}

void execute_repeat_single_double(struct active_buffers* buffers, struct operation* operation) {
    size_t src_index1 = operation->src_index1;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE src1 = buffers->working_buffers->double_buffer[src_index1];
        for (size_t j=0; j < operation->aux_length; ++j) {
            buffers->working_buffers->double_buffer[dst_index] = src1;
            dst_index += 1;
        }
        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
    }
}

void execute_reverse_int(struct active_buffers* buffers, struct operation* operation) {
    size_t dst_index = operation->dst_index + operation->length - 1;
    size_t src_index1 = operation->src_index1;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src1 = buffers->working_buffers->int_buffer[src_index1];
        buffers->working_buffers->int_buffer[dst_index] = src1;
        dst_index -= 1;
        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
    }
}

void execute_reverse_double(struct active_buffers* buffers, struct operation* operation) {
    size_t dst_index = operation->dst_index + operation->length - 1;
    size_t src_index1 = operation->src_index1;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE src1 = buffers->working_buffers->double_buffer[src_index1];
        buffers->working_buffers->double_buffer[dst_index] = src1;
        dst_index -= 1;
        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
    }
}


void execute_choose_int(struct active_buffers* buffers, struct operation* operation) {
    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    size_t src_index3 = operation->aux_index;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_INT src1 = buffers->working_buffers->int_buffer[src_index1];
        NSVM_INT src2 = buffers->working_buffers->int_buffer[src_index2];
        NSVM_INT src3 = buffers->working_buffers->int_buffer[src_index3];
        NSVM_INT result = src3 ? src1 : src2;
        buffers->working_buffers->int_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        src_index3 += NSVM_OPERATION_INCREMENTS_AUX_INDEX(operation);
        dst_index += 1;
    }
}

void execute_choose_double(struct active_buffers* buffers, struct operation* operation) {
    size_t src_index1 = operation->src_index1;
    size_t src_index2 = operation->src_index2;
    size_t src_index3 = operation->aux_index;
    size_t dst_index = operation->dst_index;
    for (size_t i=0; i < operation->length; ++i) {
        NSVM_DOUBLE src1 = buffers->working_buffers->double_buffer[src_index1];
        NSVM_DOUBLE src2 = buffers->working_buffers->double_buffer[src_index2];
        NSVM_INT src3 = buffers->working_buffers->int_buffer[src_index3];
        NSVM_DOUBLE result = src3 ? src1 : src2;
        buffers->working_buffers->double_buffer[dst_index] = result;

        src_index1 += NSVM_OPERATION_INCREMENTS_SRC_INDEX1(operation);
        src_index2 += NSVM_OPERATION_INCREMENTS_SRC_INDEX2(operation);
        src_index3 += NSVM_OPERATION_INCREMENTS_AUX_INDEX(operation);
        dst_index += 1;
    }
}

void execute_random(struct active_buffers* buffers, struct operation* operation) {
    int64_t seed = buffers->working_buffers->int_buffer[operation->src_index1];
    double* dst_buf = buffers->working_buffers->double_buffer + operation->dst_index;
    generate_random_sequence(seed, dst_buf, operation->length);
}

void execute_random_permutation(struct active_buffers* buffers, struct operation* operation) {
    int64_t seed = buffers->working_buffers->int_buffer[operation->src_index1];
    int64_t real_count = buffers->working_buffers->int_buffer[operation->src_index2];
    int64_t* dst_buf = buffers->working_buffers->int_buffer + operation->dst_index;
    generate_random_permutation(seed, dst_buf, operation->length, real_count);
}

// ############### basic operations ###############


NSVM_INT identity_int(NSVM_INT a) {
    return a;
}

NSVM_DOUBLE identity_double(NSVM_DOUBLE a) {
    return a;
}


NSVM_INT bool_and(NSVM_INT a, NSVM_INT b) {
    return !!(a && b);
}

NSVM_INT bool_nand(NSVM_INT a, NSVM_INT b) {
    return !(a && b);
}

NSVM_INT bool_or(NSVM_INT a, NSVM_INT b) {
    return !!(a || b);
}

NSVM_INT bool_nor(NSVM_INT a, NSVM_INT b) {
    return !(a || b);
}

NSVM_INT bool_xor(NSVM_INT a, NSVM_INT b) {
    return (!!a && !b) | (!a && !!b) ;
}

NSVM_INT bool_not(NSVM_INT a) {
    return !a;
}


NSVM_INT round_with_mode(NSVM_DOUBLE a, int mode) {
    if (isnan(a)) {
        return 0;
    }
    int inf_sign = isinf(a);
    if (inf_sign == -1) {
        return INT64_MIN;
    }
    if (inf_sign == 1) {
        return INT64_MAX;
    }
    return (NSVM_INT)fromfp(a, mode, sizeof(NSVM_INT)*8);
}

NSVM_INT round_double(NSVM_DOUBLE a) {
    return round_with_mode(a, FP_INT_TONEARESTFROMZERO);
}

NSVM_INT roundeven_double(NSVM_DOUBLE a) {
    return round_with_mode(a, FP_INT_TONEAREST);
}

NSVM_INT floor_double(NSVM_DOUBLE a) {
    return round_with_mode(a, FP_INT_DOWNWARD);
}

NSVM_INT ceil_double(NSVM_DOUBLE a) {
    return round_with_mode(a, FP_INT_UPWARD);
}

NSVM_INT truncate_double(NSVM_DOUBLE a) {
    return round_with_mode(a, FP_INT_TOWARDZERO);
}

NSVM_DOUBLE int_to_double(NSVM_INT a) {
    return (NSVM_DOUBLE)a;
}


NSVM_INT add_int(NSVM_INT a, NSVM_INT b) {
    return a + b;
}

NSVM_INT sub_int(NSVM_INT a, NSVM_INT b) {
    return a - b;
}

NSVM_INT mul_int(NSVM_INT a, NSVM_INT b) {
    return a * b;
}

NSVM_INT div_int(NSVM_INT a, NSVM_INT b) {
    if (b == 0) { // not mathematically correct, but better than crashing
        if (a > 0) {
            return INT64_MAX;
        } else if (a < 0) {
            return INT64_MIN;
        } else {
            return 0;
        }
    }
    return a / b;
}

NSVM_INT mod_int(NSVM_INT a, NSVM_INT b) {
    if (b > 0) {
        NSVM_INT result = a % b;
        return result >= 0 ? result : b + result;
    } else if (b < 0) {
        NSVM_INT result = a % b;
        return result <= 0 ? result : b + result;
    } else return 0;
}

NSVM_INT min_int(NSVM_INT a, NSVM_INT b) {
    return a < b ? a : b;
}

NSVM_INT max_int(NSVM_INT a, NSVM_INT b) {
    return a > b ? a : b;
}

NSVM_INT cmp_equal_int(NSVM_INT a, NSVM_INT b) {
    return a == b;
}

NSVM_INT cmp_less_equal_int(NSVM_INT a, NSVM_INT b) {
    return a <= b;
}

NSVM_INT cmp_less_int(NSVM_INT a, NSVM_INT b) {
    return a < b;
}

NSVM_INT abs_int(NSVM_INT a) {
    if (a == INT64_MIN) return INT64_MAX; // negating the smallest number is undefined behavior
    return a >= 0 ? a : -a;
}


NSVM_DOUBLE add_double(NSVM_DOUBLE a, NSVM_DOUBLE b) {
    return a + b;
}

NSVM_DOUBLE sub_double(NSVM_DOUBLE a, NSVM_DOUBLE b) {
    return a - b;
}

NSVM_DOUBLE mul_double(NSVM_DOUBLE a, NSVM_DOUBLE b) {
    return a * b;
}


NSVM_DOUBLE div_double(NSVM_DOUBLE a, NSVM_DOUBLE b) {
    if (b == 0.0) return NAN;
    return a / b;
}

/*
 * Using Donald Knut's *floored division*
 */
NSVM_DOUBLE mod_double(NSVM_DOUBLE a, NSVM_DOUBLE b) {
    if (b == 0.0) return 0.0;
    if (b > 0.0) {
        NSVM_DOUBLE result = fmod(a, b);
        return result >= 0 ? result : b + result;
    } else if (b < 0.0) {
        NSVM_DOUBLE result = fmod(a, b);
        return result <= 0 ? result : b + result;
    } else return NAN;
}


NSVM_INT cmp_equal_double(NSVM_DOUBLE a, NSVM_DOUBLE b) {
    return a == b;
}

NSVM_INT cmp_less_equal_double(NSVM_DOUBLE a, NSVM_DOUBLE b) {
    return a <= b;
}

NSVM_INT cmp_less_double(NSVM_DOUBLE a, NSVM_DOUBLE b) {
    return a < b;
}

NSVM_INT least_significant_byte(NSVM_INT a) {
    return a & 0xff;
}

NSVM_INT second_least_significant_byte(NSVM_INT a) {
    return (a & 0xff00) >> 8;
}


NSVM_DOUBLE hsv_to_red(NSVM_DOUBLE hue, NSVM_DOUBLE saturation, NSVM_DOUBLE value) {
    struct rgb_color rgb;
    hue_to_rgb(hue, &rgb);
    return apply_saturation_and_value(rgb.red, saturation, value);
}

NSVM_DOUBLE hsv_to_green(NSVM_DOUBLE hue, NSVM_DOUBLE saturation, NSVM_DOUBLE value) {
    struct rgb_color rgb;
    hue_to_rgb(hue, &rgb);
    return apply_saturation_and_value(rgb.green, saturation, value);
}

NSVM_DOUBLE hsv_to_blue(NSVM_DOUBLE hue, NSVM_DOUBLE saturation, NSVM_DOUBLE value) {
    struct rgb_color rgb;
    hue_to_rgb(hue, &rgb);
    return apply_saturation_and_value(rgb.blue, saturation, value);
}

NSVM_DOUBLE rgb_to_hue(NSVM_DOUBLE red, NSVM_DOUBLE green, NSVM_DOUBLE blue) {
    struct rgb_color rgb;
    rgb.red = red;
    rgb.green = green;
    rgb.blue = blue;
    double minimum = rgb_minimum(&rgb);
    double maximum = rgb_maximum(&rgb);
    double value = rgb_to_value_helper(minimum, maximum);
    double saturation = rgb_to_saturation_helper(minimum, maximum, value);
    double hue = rgb_to_hue_helper(&rgb, minimum, maximum, value, saturation);
    return hue;
}

NSVM_DOUBLE rgb_to_saturation(NSVM_DOUBLE red, NSVM_DOUBLE green, NSVM_DOUBLE blue) {
    struct rgb_color rgb;
    rgb.red = red;
    rgb.green = green;
    rgb.blue = blue;
    double minimum = rgb_minimum(&rgb);
    double maximum = rgb_maximum(&rgb);
    double value = rgb_to_value_helper(minimum, maximum);
    double saturation = rgb_to_saturation_helper(minimum, maximum, value);
    return saturation;
}

NSVM_DOUBLE rgb_to_value(NSVM_DOUBLE red, NSVM_DOUBLE green, NSVM_DOUBLE blue) {
    struct rgb_color rgb;
    rgb.red = red;
    rgb.green = green;
    rgb.blue = blue;
    double minimum = rgb_minimum(&rgb);
    double maximum = rgb_maximum(&rgb);
    double value = rgb_to_value_helper(minimum, maximum);
    return value;
}

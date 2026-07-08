#include <stdio.h>
#include <math.h>
#include <string.h>

#include "nsvm.h"
#include "implementations.h"

#define HANDLE_BASIC_OP(type, op, impl) \
    case (op): \
        execute_basic_operation_##type(buffers, operation, (impl)); \
        break;

#define DELEGATE_OP(op, impl) \
    case (op): \
        (impl)(buffers, operation); \
        break;

void execute_program(struct active_buffers* buffers, struct operation* program, size_t program_length) {
    for (size_t i=0; i < program_length; ++i) {
        struct operation* operation = program+i;
        switch(NSVM_OPERATION_OPCODE(operation)) {

            DELEGATE_OP(NSVM_SET_EXTENT, execute_set_extent)

            HANDLE_BASIC_OP(ii, NSVM_OP_COPY_INT, identity_int)
            HANDLE_BASIC_OP(dd, NSVM_OP_COPY_DOUBLE, identity_double)



            DELEGATE_OP(NSVM_OP_SINGLE_INT_CONSTANT, execute_single_int_constant)
            DELEGATE_OP(NSVM_OP_SINGLE_DOUBLE_CONSTANT, execute_single_double_constant)


            DELEGATE_OP(NSVM_OP_READ_INT_VARIABLE, execute_read_int_variable)
            DELEGATE_OP(NSVM_OP_READ_DOUBLE_VARIABLE, execute_read_double_variable)
            DELEGATE_OP(NSVM_OP_WRITE_INT_VARIABLE, execute_write_int_variable)
            DELEGATE_OP(NSVM_OP_WRITE_DOUBLE_VARIABLE, execute_write_double_variable)

            DELEGATE_OP(NSVM_OP_READ_INT_VARIABLE_ELEMENT, execute_read_int_variable_element)
            DELEGATE_OP(NSVM_OP_READ_DOUBLE_VARIABLE_ELEMENT, execute_read_double_variable_element)
            DELEGATE_OP(NSVM_OP_WRITE_INT_VARIABLE_ELEMENT, execute_write_int_variable_element)
            DELEGATE_OP(NSVM_OP_WRITE_DOUBLE_VARIABLE_ELEMENT, execute_write_double_variable_element)

            DELEGATE_OP(NSVM_OP_READ_INT_ARRAY_ELEMENT, execute_read_int_array_element)
            DELEGATE_OP(NSVM_OP_READ_DOUBLE_ARRAY_ELEMENT, execute_read_double_array_element)
            DELEGATE_OP(NSVM_OP_REPLACE_INT_ARRAY_ELEMENT, execute_replace_int_array_element)
            DELEGATE_OP(NSVM_OP_REPLACE_DOUBLE_ARRAY_ELEMENT, execute_replace_double_array_element)

            DELEGATE_OP(NSVM_OP_READ_INT_STORAGE, execute_read_int_storage)
            DELEGATE_OP(NSVM_OP_READ_DOUBLE_STORAGE, execute_read_double_storage)
            DELEGATE_OP(NSVM_OP_WRITE_INT_STORAGE, execute_write_int_storage)
            DELEGATE_OP(NSVM_OP_WRITE_DOUBLE_STORAGE, execute_write_double_storage)

            DELEGATE_OP(NSVM_OP_READ_INT_CONSTANT, execute_read_int_constant)
            DELEGATE_OP(NSVM_OP_READ_DOUBLE_CONSTANT, execute_read_double_constant)

            DELEGATE_OP(NSVM_OP_WRITE_INT_FEEDBACK, execute_write_int_feedback)
            DELEGATE_OP(NSVM_OP_WRITE_DOUBLE_FEEDBACK, execute_write_double_feedback)

            DELEGATE_OP(NSVM_OP_CONCATENATE_INT, execute_concatenate_int)
            DELEGATE_OP(NSVM_OP_CONCATENATE_DOUBLE, execute_concatenate_double)
            DELEGATE_OP(NSVM_OP_REPEAT_INT, execute_repeat_int)
            DELEGATE_OP(NSVM_OP_REPEAT_DOUBLE, execute_repeat_double)
            DELEGATE_OP(NSVM_OP_REPEAT_SINGLE_INT, execute_repeat_single_int)
            DELEGATE_OP(NSVM_OP_REPEAT_SINGLE_DOUBLE, execute_repeat_single_double)
            DELEGATE_OP(NSVM_OP_REVERSE_INT, execute_reverse_int)
            DELEGATE_OP(NSVM_OP_REVERSE_DOUBLE, execute_reverse_double)

            DELEGATE_OP(NSVM_OP_CHOOSE_INT, execute_choose_int)
            DELEGATE_OP(NSVM_OP_CHOOSE_DOUBLE, execute_choose_double)

            HANDLE_BASIC_OP(iii, NSVM_OP_BOOL_AND, bool_and)
            HANDLE_BASIC_OP(iii, NSVM_OP_BOOL_NAND, bool_nand)
            HANDLE_BASIC_OP(iii, NSVM_OP_BOOL_OR, bool_or)
            HANDLE_BASIC_OP(iii, NSVM_OP_BOOL_NOR, bool_nor)
            HANDLE_BASIC_OP(iii, NSVM_OP_BOOL_XOR, bool_xor)
            HANDLE_BASIC_OP(ii, NSVM_OP_BOOL_NOT, bool_not)


            HANDLE_BASIC_OP(id, NSVM_OP_ROUND, round_double)
            HANDLE_BASIC_OP(id, NSVM_OP_ROUNDEVEN, roundeven_double)
            HANDLE_BASIC_OP(id, NSVM_OP_FLOOR, floor_double)
            HANDLE_BASIC_OP(id, NSVM_OP_CEIL, ceil_double)
            HANDLE_BASIC_OP(id, NSVM_OP_TRUNCATE, truncate_double)

            HANDLE_BASIC_OP(di, NSVM_OP_INT_TO_DOUBLE, int_to_double)

            HANDLE_BASIC_OP(iii, NSVM_OP_ADD_INT, add_int)
            HANDLE_BASIC_OP(iii, NSVM_OP_SUB_INT, sub_int)
            HANDLE_BASIC_OP(iii, NSVM_OP_MUL_INT, mul_int)
            HANDLE_BASIC_OP(iii, NSVM_OP_DIV_INT, div_int)
            HANDLE_BASIC_OP(iii, NSVM_OP_MOD_INT, mod_int)
            HANDLE_BASIC_OP(iii, NSVM_OP_MIN_INT, min_int)
            HANDLE_BASIC_OP(iii, NSVM_OP_MAX_INT, max_int)
            HANDLE_BASIC_OP(iii, NSVM_OP_CMP_EQUAL_INT, cmp_equal_int)
            HANDLE_BASIC_OP(iii, NSVM_OP_CMP_LESS_EQUAL_INT, cmp_less_equal_int)
            HANDLE_BASIC_OP(iii, NSVM_OP_CMP_LESS_INT, cmp_less_int)
            HANDLE_BASIC_OP(ii, NSVM_OP_ABS_INT, abs_int)

            HANDLE_BASIC_OP(ddd, NSVM_OP_ADD_DOUBLE, add_double)
            HANDLE_BASIC_OP(ddd, NSVM_OP_SUB_DOUBLE, sub_double)
            HANDLE_BASIC_OP(ddd, NSVM_OP_MUL_DOUBLE, mul_double)
            HANDLE_BASIC_OP(ddd, NSVM_OP_DIV_DOUBLE, div_double)
            HANDLE_BASIC_OP(ddd, NSVM_OP_MOD_DOUBLE, mod_double)
            HANDLE_BASIC_OP(ddd, NSVM_OP_MIN_DOUBLE, fmin)
            HANDLE_BASIC_OP(ddd, NSVM_OP_MAX_DOUBLE, fmax)
            HANDLE_BASIC_OP(idd, NSVM_OP_CMP_EQUAL_DOUBLE, cmp_equal_double)
            HANDLE_BASIC_OP(idd, NSVM_OP_CMP_LESS_EQUAL_DOUBLE, cmp_less_equal_double)
            HANDLE_BASIC_OP(idd, NSVM_OP_CMP_LESS_DOUBLE, cmp_less_double)
            HANDLE_BASIC_OP(dd, NSVM_OP_ABS_DOUBLE, fabs)

            HANDLE_BASIC_OP(dd, NSVM_OP_SQRT, sqrt)
            HANDLE_BASIC_OP(ddd, NSVM_OP_POW, pow)
            HANDLE_BASIC_OP(dd, NSVM_OP_EXP, exp)
            HANDLE_BASIC_OP(dd, NSVM_OP_EXPM1, expm1)
            HANDLE_BASIC_OP(dd, NSVM_OP_LOG, log)
            HANDLE_BASIC_OP(dd, NSVM_OP_LOG2, log2)
            HANDLE_BASIC_OP(dd, NSVM_OP_LOG10, log10)
            HANDLE_BASIC_OP(dd, NSVM_OP_LOG1P, log1p)
            HANDLE_BASIC_OP(dd, NSVM_OP_SIN, sin)
            HANDLE_BASIC_OP(dd, NSVM_OP_COS, cos)
            HANDLE_BASIC_OP(dd, NSVM_OP_TAN, tan)
            HANDLE_BASIC_OP(dd, NSVM_OP_ASIN, asin)
            HANDLE_BASIC_OP(dd, NSVM_OP_ACOS, acos)
            HANDLE_BASIC_OP(dd, NSVM_OP_ATAN, atan)
            HANDLE_BASIC_OP(dd, NSVM_OP_SINH, sinh)
            HANDLE_BASIC_OP(dd, NSVM_OP_COSH, cosh)
            HANDLE_BASIC_OP(dd, NSVM_OP_TANH, tanh)
            HANDLE_BASIC_OP(dd, NSVM_OP_ASINH, asinh)
            HANDLE_BASIC_OP(dd, NSVM_OP_ACOSH, acosh)
            HANDLE_BASIC_OP(dd, NSVM_OP_ATANH, atanh)
            HANDLE_BASIC_OP(ddd, NSVM_OP_ATAN2, atan2)

            DELEGATE_OP(NSVM_OP_RANDOM, execute_random)
            DELEGATE_OP(NSVM_OP_RANDOM_PERMUTATION, execute_random_permutation)

            HANDLE_BASIC_OP(ii, NSVM_OP_LEAST_SIGNIFICANT_BYTE, least_significant_byte)
            HANDLE_BASIC_OP(ii, NSVM_OP_SECOND_LEAST_SIGNIFICANT_BYTE, second_least_significant_byte)

            HANDLE_BASIC_OP(dddd, NSVM_OP_HSV_TO_RED, hsv_to_red)
            HANDLE_BASIC_OP(dddd, NSVM_OP_HSV_TO_GREEN, hsv_to_green)
            HANDLE_BASIC_OP(dddd, NSVM_OP_HSV_TO_BLUE, hsv_to_blue)

            HANDLE_BASIC_OP(dddd, NSVM_OP_RGB_TO_HUE, rgb_to_hue)
            HANDLE_BASIC_OP(dddd, NSVM_OP_RGB_TO_SATURATION, rgb_to_saturation)
            HANDLE_BASIC_OP(dddd, NSVM_OP_RGB_TO_VALUE, rgb_to_value)

            default:
                fprintf(stderr, "unsupported operation. stopping execution\n");
                return;
        }
    }
}

static NSVM_INT get_activation_variable_int(struct indexed_buffers* variable_buffers, struct step_information* step) {
    uint32_t base = variable_buffers->int_bases[step->activation_variable_index];
    return variable_buffers->int_buffer[base + step->activation_variable_offset];
}

static NSVM_DOUBLE get_activation_variable_double(struct indexed_buffers* variable_buffers, struct step_information* step) {
    uint32_t base = variable_buffers->double_bases[step->activation_variable_index];
    return variable_buffers->double_buffer[base + step->activation_variable_offset];
}

static bool step_is_active(struct indexed_buffers* variable_buffers, struct step_information* step) {
    bool active;
    if ((step->activation_mode & ACTIVATION_MODE_TYPE_MASK) == ACTIVATION_MODE_INT) {
        switch(step->activation_mode & ACTIVATION_MODE_RAWOP_MASK) {
            case ACTIVATION_MODE_ALWAYS:
                active = true;
                break;
            case ACTIVATION_MODE_EQUAL:
                active = get_activation_variable_int(variable_buffers, step) == step->comparison_value_int;
                break;
            case ACTIVATION_MODE_LESS:
                active = get_activation_variable_int(variable_buffers, step) < step->comparison_value_int;
                break;
            case ACTIVATION_MODE_LESS_EQUAL:
                active = get_activation_variable_int(variable_buffers, step) <= step->comparison_value_int;
                break;
            default:
                __builtin_unreachable();
        }
    } else { // ACTIVATION_MODE_DOUBLE
        switch(step->activation_mode & ACTIVATION_MODE_RAWOP_MASK) {
            case ACTIVATION_MODE_ALWAYS:
                active = true;
                break;
            case ACTIVATION_MODE_EQUAL:
                active = get_activation_variable_double(variable_buffers, step) == step->comparison_value_double;
                break;
            case ACTIVATION_MODE_LESS:
                active = get_activation_variable_double(variable_buffers, step) < step->comparison_value_double;
                break;
            case ACTIVATION_MODE_LESS_EQUAL:
                active = get_activation_variable_double(variable_buffers, step) <= step->comparison_value_double;
                break;
            default:
                __builtin_unreachable();
        }
    }

    if (step->activation_mode & ACTIVATION_MODE_NEGATED) {
        active = !active;
    }

    return active;
}

void execute_step(struct direct_buffers* working_buffers, struct indexed_buffers* variable_buffers, struct step_information* step) {
    if (step_is_active(variable_buffers, step)) {
        struct active_buffers buffers;
        buffers.working_buffers = working_buffers;
        buffers.variable_buffers = variable_buffers;
        buffers.constant_buffers = step->constant_buffers;
        buffers.storage_buffers = step->storage_buffers;
        buffers.feedback_buffers = step->feedback_buffers;

        execute_program(&buffers, step->program, step->program_length);
    }
}

void execute_pipeline(struct pipeline_information* pipeline) {
    for (size_t i = 0; i < pipeline->num_steps; ++i) {
        execute_step(pipeline->working_buffers, pipeline->variable_buffers, &pipeline->steps[i]);
    }
}


bool compare_int_arrays(struct indexed_buffers* first, struct indexed_buffers* second, uint32_t first_index, uint32_t second_index, uint32_t length) {
    uint32_t first_base = first->int_bases[first_index];
    uint32_t second_base = second->int_bases[second_index];
    return !memcmp(&first->int_buffer[first_base], &second->int_buffer[second_base], sizeof(NSVM_INT) * length);
}

bool compare_double_arrays(struct indexed_buffers* first, struct indexed_buffers* second, uint32_t first_index, uint32_t second_index, uint32_t length) {
    uint32_t first_base = first->double_bases[first_index];
    uint32_t second_base = second->double_bases[second_index];
    return !memcmp(&first->double_buffer[first_base], &second->double_buffer[second_base], sizeof(NSVM_DOUBLE) * length);
}


void load_int_bytes(struct indexed_buffers* buffers,  uint32_t index, unsigned char* result, uint32_t length) {
    uint32_t base = buffers->int_bases[index];
    for (uint32_t i = 0; i < length; ++i) {
        result[i] = (unsigned char)max_int(0, min_int(255, buffers->int_buffer[base + i]));
    }
}

void load_double_bytes(struct indexed_buffers* buffers,  uint32_t index, unsigned char* result, uint32_t length) {
    uint32_t base = buffers->double_bases[index];
    for (uint32_t i = 0; i < length; ++i) {
        result[i] = (unsigned char)fmax(0.0, fmin(255.5, buffers->double_buffer[base + i]));
    }
}
void store_int_bytes(struct indexed_buffers* buffers,  uint32_t index, unsigned char* result, uint32_t length) {
    uint32_t base = buffers->int_bases[index];
    for (uint32_t i = 0; i < length; ++i) {
        buffers->int_buffer[base + i] = (NSVM_INT)result[i];
    }
}
void store_double_bytes(struct indexed_buffers* buffers,  uint32_t index, unsigned char* result, uint32_t length) {
    uint32_t base = buffers->double_bases[index];
    for (uint32_t i = 0; i < length; ++i) {
        buffers->double_buffer[base + i] = (NSVM_DOUBLE)result[i];
    }
}

void copy_buffers(struct indexed_buffers* dst, struct indexed_buffers* src, uint32_t int_buffer_size, uint32_t double_buffer_size) {
    memcpy(dst->int_buffer, src->int_buffer, sizeof(NSVM_INT)*int_buffer_size);
    memcpy(dst->double_buffer, src->double_buffer, sizeof(NSVM_DOUBLE)*double_buffer_size);
}

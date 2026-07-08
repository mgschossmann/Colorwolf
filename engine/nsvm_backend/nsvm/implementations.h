#ifndef NSVM_IMPLEMENTATIONS_H_INCLUDED
#define NSVM_IMPLEMENTATIONS_H_INCLUDED

#include <math.h>
#include "nsvm.h"

typedef NSVM_DOUBLE (*NSVM_OPFUNC_DDDD)(NSVM_DOUBLE, NSVM_DOUBLE, NSVM_DOUBLE);
typedef NSVM_DOUBLE (*NSVM_OPFUNC_DDD)(NSVM_DOUBLE, NSVM_DOUBLE);
typedef NSVM_INT (*NSVM_OPFUNC_IDD)(NSVM_DOUBLE, NSVM_DOUBLE);
typedef NSVM_INT (*NSVM_OPFUNC_III)(NSVM_INT, NSVM_INT);
typedef NSVM_DOUBLE (*NSVM_OPFUNC_DD)(NSVM_DOUBLE);
typedef NSVM_DOUBLE (*NSVM_OPFUNC_DI)(NSVM_INT);
typedef NSVM_INT (*NSVM_OPFUNC_ID)(NSVM_DOUBLE);
typedef NSVM_INT (*NSVM_OPFUNC_II)(NSVM_INT);

void execute_set_extent(struct active_buffers* buffers, struct operation* operation);

void execute_basic_operation_dddd(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_DDDD op);
void execute_basic_operation_ddd(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_DDD op);
void execute_basic_operation_idd(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_IDD op);
void execute_basic_operation_iii(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_III op);
void execute_basic_operation_dd(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_DD op);
void execute_basic_operation_di(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_DI op);
void execute_basic_operation_id(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_ID op);
void execute_basic_operation_ii(struct active_buffers* buffers, struct operation* operation, NSVM_OPFUNC_II op);


void execute_single_int_constant(struct active_buffers* buffers, struct operation* operation);
void execute_single_double_constant(struct active_buffers* buffers, struct operation* operation);

void execute_read_int_variable(struct active_buffers* buffers, struct operation* operation);
void execute_read_double_variable(struct active_buffers* buffers, struct operation* operation);

void execute_write_int_variable(struct active_buffers* buffers, struct operation* operation);
void execute_write_double_variable(struct active_buffers* buffers, struct operation* operation);

void execute_read_int_variable_element(struct active_buffers* buffers, struct operation* operation);
void execute_read_double_variable_element(struct active_buffers* buffers, struct operation* operation);

void execute_write_int_variable_element(struct active_buffers* buffers, struct operation* operation);
void execute_write_double_variable_element(struct active_buffers* buffers, struct operation* operation);

void execute_read_int_array_element(struct active_buffers* buffers, struct operation* operation);
void execute_read_double_array_element(struct active_buffers* buffers, struct operation* operation);

void execute_replace_int_array_element(struct active_buffers* buffers, struct operation* operation);
void execute_replace_double_array_element(struct active_buffers* buffers, struct operation* operation);

void execute_read_int_storage(struct active_buffers* buffers, struct operation* operation);
void execute_read_double_storage(struct active_buffers* buffers, struct operation* operation);

void execute_write_int_storage(struct active_buffers* buffers, struct operation* operation);
void execute_write_double_storage(struct active_buffers* buffers, struct operation* operation);

void execute_read_int_constant(struct active_buffers* buffers, struct operation* operation);
void execute_read_double_constant(struct active_buffers* buffers, struct operation* operation);

void execute_write_int_feedback(struct active_buffers* buffers, struct operation* operation);
void execute_write_double_feedback(struct active_buffers* buffers, struct operation* operation);

void execute_concatenate_int(struct active_buffers* buffers, struct operation* operation);
void execute_concatenate_double(struct active_buffers* buffers, struct operation* operation);
void execute_repeat_int(struct active_buffers* buffers, struct operation* operation);
void execute_repeat_double(struct active_buffers* buffers, struct operation* operation);
void execute_repeat_single_int(struct active_buffers* buffers, struct operation* operation);
void execute_repeat_single_double(struct active_buffers* buffers, struct operation* operation);
void execute_reverse_int(struct active_buffers* buffers, struct operation* operation);
void execute_reverse_double(struct active_buffers* buffers, struct operation* operation);

void execute_choose_int(struct active_buffers* buffers, struct operation* operation);
void execute_choose_double(struct active_buffers* buffers, struct operation* operation);

void execute_random(struct active_buffers* buffers, struct operation* operation);
void execute_random_permutation(struct active_buffers* buffers, struct operation* operation);

NSVM_INT identity_int(NSVM_INT a);
NSVM_DOUBLE identity_double(NSVM_DOUBLE a);

NSVM_INT bool_and(NSVM_INT a, NSVM_INT b);
NSVM_INT bool_nand(NSVM_INT a, NSVM_INT b);
NSVM_INT bool_or(NSVM_INT a, NSVM_INT b);
NSVM_INT bool_nor(NSVM_INT a, NSVM_INT b);
NSVM_INT bool_xor(NSVM_INT a, NSVM_INT b);
NSVM_INT bool_not(NSVM_INT a);

NSVM_INT round_double(NSVM_DOUBLE a);
NSVM_INT roundeven_double(NSVM_DOUBLE a);
NSVM_INT floor_double(NSVM_DOUBLE a);
NSVM_INT ceil_double(NSVM_DOUBLE a);
NSVM_INT truncate_double(NSVM_DOUBLE a);

NSVM_DOUBLE int_to_double(NSVM_INT a);


NSVM_INT add_int(NSVM_INT a, NSVM_INT b);
NSVM_INT sub_int(NSVM_INT a, NSVM_INT b);
NSVM_INT mul_int(NSVM_INT a, NSVM_INT b);
NSVM_INT div_int(NSVM_INT a, NSVM_INT b);
NSVM_INT mod_int(NSVM_INT a, NSVM_INT b);
NSVM_INT min_int(NSVM_INT a, NSVM_INT b);
NSVM_INT max_int(NSVM_INT a, NSVM_INT b);
NSVM_INT cmp_equal_int(NSVM_INT a, NSVM_INT b);
NSVM_INT cmp_less_equal_int(NSVM_INT a, NSVM_INT b);
NSVM_INT cmp_less_int(NSVM_INT a, NSVM_INT b);
NSVM_INT abs_int(NSVM_INT a); // must be implemented because of undefined behavior: smallest value -> largest value

NSVM_DOUBLE add_double(NSVM_DOUBLE a, NSVM_DOUBLE b);
NSVM_DOUBLE sub_double(NSVM_DOUBLE a, NSVM_DOUBLE b);
NSVM_DOUBLE mul_double(NSVM_DOUBLE a, NSVM_DOUBLE b);
NSVM_DOUBLE div_double(NSVM_DOUBLE a, NSVM_DOUBLE b);
NSVM_DOUBLE mod_double(NSVM_DOUBLE a, NSVM_DOUBLE b);
//fmin
//fmax
NSVM_INT cmp_equal_double(NSVM_DOUBLE a, NSVM_DOUBLE b);
NSVM_INT cmp_less_equal_double(NSVM_DOUBLE a, NSVM_DOUBLE b);
NSVM_INT cmp_less_double(NSVM_DOUBLE a, NSVM_DOUBLE b);
//fabs

NSVM_INT least_significant_byte(NSVM_INT a);
NSVM_INT second_least_significant_byte(NSVM_INT a);

NSVM_DOUBLE hsv_to_red(NSVM_DOUBLE hue, NSVM_DOUBLE saturation, NSVM_DOUBLE value);
NSVM_DOUBLE hsv_to_green(NSVM_DOUBLE hue, NSVM_DOUBLE saturation, NSVM_DOUBLE value);
NSVM_DOUBLE hsv_to_blue(NSVM_DOUBLE hue, NSVM_DOUBLE saturation, NSVM_DOUBLE value);
NSVM_DOUBLE rgb_to_hue(NSVM_DOUBLE red, NSVM_DOUBLE green, NSVM_DOUBLE blue);
NSVM_DOUBLE rgb_to_saturation(NSVM_DOUBLE red, NSVM_DOUBLE green, NSVM_DOUBLE blue);
NSVM_DOUBLE rgb_to_value(NSVM_DOUBLE red, NSVM_DOUBLE green, NSVM_DOUBLE blue);


#endif //NSVM_IMPLEMENTATIONS_H_INCLUDED

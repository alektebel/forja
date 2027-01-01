/* Provided, not an exercise: lets check.py tell an unwritten function from a wrong one. */
#include <omp.h>

static int missing = 0;

void not_written(int stage) { missing = stage; }
int which_missing(void) { int s = missing; missing = 0; return s; }
int has_avx2(void) { return __builtin_cpu_supports("avx2") && __builtin_cpu_supports("fma"); }
int threads(void) { return omp_get_max_threads(); }

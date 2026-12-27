// LD_PRELOAD shim: how long does a C++ tool spend inside H5Dread (disk or page cache + decompression)?
// Prints to stderr at exit. BENCH_T0 is CLOCK_MONOTONIC seconds at process launch, set by time_tool.py.
//   gcc -O2 -shared -fPIC -o h5read_shim.so h5read_shim.c -ldl
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <hdf5.h>

static double total, first = -1, last;
static long calls;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

herr_t H5Dread(hid_t d, hid_t mt, hid_t ms, hid_t fs, hid_t pl, void *buf) {
  static herr_t (*real)(hid_t, hid_t, hid_t, hid_t, hid_t, void *);
  if (!real) real = dlsym(RTLD_NEXT, "H5Dread");
  double t0 = now();
  if (first < 0) first = t0;
  herr_t r = real(d, mt, ms, fs, pl, buf);
  last = now();
  total += last - t0;
  calls++;
  return r;
}

__attribute__((destructor)) static void report(void) {
  const char *s = getenv("BENCH_T0");
  if (!calls || !s) return;
  double t0 = atof(s), end = now();
  fprintf(stderr, "BENCH_PHASES {\"startup_s\": %.4f, \"read_s\": %.4f, \"read_calls\": %ld, \"end_s\": %.4f}\n",
          first - t0, total, calls, end - t0);
}

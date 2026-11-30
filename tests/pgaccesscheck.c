// Black-box checks of 32-bit accessed masks and failure atomicity.
#include "kernel/types.h"
#include "kernel/riscv.h"
#include "kernel/memlayout.h"
#include "kernel/sysinfo.h"
#include "user/user.h"

static volatile char *pages;
static char *heap_start;
static uint mask;

static void
check(int ok, char *message)
{
  if(!ok){
    fprintf(2, "PGACCESS_FAIL: %s\n", message);
    exit(1);
  }
}

static uint64
freebytes(void)
{
  struct sysinfo info;
  check(sysinfo(&info) == 0, "sysinfo");
  return info.freemem;
}

static void
reset(void)
{
  check(pgaccess((void *)pages, 32, &mask) == 0, "clear measured region");
}

static void
masks(void)
{
  struct { uint before, bits, after; } out = {0x12345678, 0, 0x87654321};
  reset();
  pages[0] = 1;
  pages[5 * PGSIZE] = 1;
  pages[31 * PGSIZE] = 1;
  check(pgaccess((void *)pages, 32, &out.bits) == 0, "32-page query");
  check(out.bits == ((1U << 0) | (1U << 5) | (1U << 31)), "low and high mask bits");
  check(out.before == 0x12345678 && out.after == 0x87654321, "exactly four output bytes");
  check(pgaccess((void *)pages, 32, &mask) == 0 && mask == 0, "access bits cleared");
  for(int i = 0; i < 16; i++){
    pages[31 * PGSIZE]++;
    check(pgaccess((void *)pages, 32, &mask) == 0 && mask == (1U << 31), "reaccess after clear");
    check(pgaccess((void *)pages, 32, &mask) == 0 && mask == 0, "repeat empty query");
  }
  pages[31 * PGSIZE]++;
  check(pgaccess((void *)(pages + 31 * PGSIZE), 1, &mask) == 0 && mask == 1,
        "single-page query uses bit zero");
  printf("PGACCESS_MASKS_OK\n");
}

static void
rejected(void *base, int n, void *output)
{
  reset();
  pages[2 * PGSIZE]++;
  mask = 0x5a5a5a5a;
  check(pgaccess(base, n, output) == -1, "invalid query rejected");
  check(mask == 0x5a5a5a5a, "failed query leaves valid output unchanged");
  check(pgaccess((void *)pages, 32, &mask) == 0 && mask == (1U << 2),
        "failed query preserves accessed history");
}

static void
ranges(void)
{
  int counts[] = {0, -1, 33, 2147483647};
  for(int i = 0; i < sizeof(counts) / sizeof(counts[0]); i++)
    rejected((void *)pages, counts[i], &mask);
  rejected((void *)(pages + 1), 1, &mask);
  rejected((void *)MAXVA, 1, &mask);
  rejected((void *)(MAXVA - PGSIZE), 2, &mask);
  rejected((void *)(~0UL - PGSIZE + 1), 2, &mask);
  rejected(sbrk(0), 1, &mask);
  rejected((void *)(pages + 32 * PGSIZE), 2, &mask);
  rejected(heap_start - 3 * PGSIZE, 1, &mask); // Guard below two stack pages.
  rejected((void *)USYSCALL, 1, &mask); // Outside the agreed heap-sized scan range.
  // Valid low pages followed by the non-user guard: no partial output update.
  rejected(0, (int)((uint64)heap_start / PGSIZE) - 2, &mask);
  printf("PGACCESS_RANGES_OK\n");
}

static void
badbuffers(void)
{
  void *outputs[] = {0, (void *)MAXVA, (void *)(MAXVA - 2), (void *)~0UL,
                    (void *)USYSCALL, (void *)TRAPFRAME,
                    heap_start - 3 * PGSIZE, sbrk(0), sbrk(0) - 2};
  for(int i = 0; i < sizeof(outputs) / sizeof(outputs[0]); i++)
    rejected((void *)pages, 32, outputs[i]);
  printf("PGACCESS_BADBUFFERS_OK\n");
}

static void
buffers(void)
{
  char *cross = (char *)pages + PGSIZE - 2;
  char *last = sbrk(0) - sizeof(uint);
  uint value;
  reset();
  pages[20 * PGSIZE]++;
  check(pgaccess((void *)(pages + 20 * PGSIZE), 1, cross) == 0, "output across writable pages");
  memmove(&value, cross, sizeof(value));
  check(value == 1, "cross-page mask copied completely");
  pages[20 * PGSIZE]++;
  check(pgaccess((void *)(pages + 20 * PGSIZE), 1, last) == 0, "output exactly at heap end");
  memmove(&value, last, sizeof(value));
  check(value == 1, "heap-end mask");
  printf("PGACCESS_BUFFERS_OK\n");
}

static void
isolation(void)
{
  reset();
  uint64 before = freebytes();
  int pid = fork(), status;
  check(pid >= 0, "fork");
  if(pid == 0){
    reset();
    pages[4 * PGSIZE]++;
    check(pgaccess((void *)pages, 32, &mask) == 0 && mask == (1U << 4), "child accessed mask");
    exit(0);
  }
  check(wait(&status) == pid && status == 0, "child test completes");
  check(pgaccess((void *)pages, 32, &mask) == 0 && mask == 0, "child access does not mark parent");
  for(int i = 0; i < 256; i++){
    pages[7 * PGSIZE]++;
    check(pgaccess((void *)pages, 32, &mask) == 0 && mask == (1U << 7), "repeated parent query");
  }
  check(freebytes() == before, "queries and reaped child do not leak memory");
  printf("PGACCESS_ISOLATION_OK\n");
}

int
main(int argc, char **argv)
{
  check(argc == 2, "usage: pgaccesscheck group");
  heap_start = sbrk(0);
  check((uint64)heap_start % PGSIZE == 0, "initial heap is page aligned");
  pages = (char *)sbrk(33 * PGSIZE);
  check((void *)pages != (void *)-1, "allocate measured pages");
  if(strcmp(argv[1], "masks") == 0) masks();
  else if(strcmp(argv[1], "ranges") == 0) ranges();
  else if(strcmp(argv[1], "badbuffers") == 0) badbuffers();
  else if(strcmp(argv[1], "buffers") == 0) buffers();
  else if(strcmp(argv[1], "isolation") == 0) isolation();
  else check(0, "unknown group");
  check(sbrk(-33 * PGSIZE) != (char *)-1, "release measured pages");
  exit(0);
}

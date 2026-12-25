/* The little of MOS that the demo uses, for the browser. Time only passes in waitvblank(). */
#ifndef SHIM_H
#define SHIM_H
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef uint32_t uint24_t;
#define JS(n) __attribute__((import_module("env"), import_name(#n)))
JS(out) void js_out(const char *p, uint32_t n);
JS(vblank) void js_vblank(void);
JS(open) uint8_t js_open(const char *name);
JS(read) uint32_t js_read(uint8_t h, char *p, uint32_t n);
JS(random) uint32_t js_random(void);
#define FA_READ 1
#define FA_WRITE 2
#define FA_CREATE_ALWAYS 8
#define FA_OPEN_APPEND 0x30
struct keyboard_event_t { uint8_t ascii, kmod, vkey, isdown; };
static uint32_t shim_time; static uint8_t shim_keys[16], shim_nkeys;
static inline void mos_puts(const char *p, uint32_t n, char d) { (void)d; js_out(p, n); }
static inline uint8_t mos_fopen(const char *n, uint8_t m) { return m == FA_READ ? js_open(n) : 0; }
static inline uint32_t mos_fread(uint8_t h, char *p, uint32_t n) { return js_read(h, p, n); }
static inline uint32_t mos_fwrite(uint8_t h, const char *p, uint32_t n) { (void)h; (void)p; return n; }
static inline void mos_fclose(uint8_t h) { (void)h; }
static inline uint32_t getsysvar_time(void) { return shim_time; }
static inline uint8_t getsysvar_cursorX(void) { return 99; }      /* the chip is never behind */
static inline void waitvblank(void) { shim_time += 2; js_vblank(); }
static inline void vdp_mode(int m) { (void)m; }
static inline void kbuf_init(uint8_t n) { (void)n; }
static inline void kbuf_deinit(void) {}
static inline bool kbuf_poll_event(struct keyboard_event_t *e)
{
    uint8_t i; if (!shim_nkeys) return false;
    e->ascii = shim_keys[0]; e->kmod = 0; e->vkey = 1; e->isdown = 1; shim_nkeys--;
    for (i = 0; i < shim_nkeys; i++) shim_keys[i] = shim_keys[i + 1];
    return true;
}
static uint8_t shim_io;
#define IO(r) shim_io
#define printf(...) ((void)0)
#endif

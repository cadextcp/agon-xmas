/* Weihnachtsdorf - a winter diorama for the Agon Light.
 *
 * MODE 8 (320x240, 64 colours). The landscape lives in the frame buffer and
 * snows in pixel by pixel; everything that moves is a VDP hardware sprite
 * (VDP 2.12+), so nothing ever has to be erased or redrawn.
 * Four trees and the tunnel mouths are sprites too: actors pass behind them,
 * and their snow is poked straight into the bitmap buffers. */
#include <agon/keyboard.h>
#include <agon/mos.h>
#include <agon/vdp.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "assets.h"

/* ---- VDU output ------------------------------------------------------- */
static uint8_t out[8192];
static uint16_t on;
/* Option -t: where does the time go? Timer 1 counts 72000 per second, 1200 per picture. */
#include <ez80f92.h>
#define PROFS 12
static uint8_t prof_on; static uint16_t prof_t; static uint32_t prof_[PROFS], prof_out, prof_wait; static uint16_t prof_max[PROFS], prof_peak, prof_over;
__attribute__((noinline)) static uint16_t ticks(void) { uint8_t l = IO(TMR1_DR_L); return (uint16_t)(0 - (l | IO(TMR1_DR_H) << 8)); }
__attribute__((noinline)) static void prof(uint8_t k)                  /* 0 ends the wait for the picture, so it closes a frame */
{
    static uint16_t n[PROFS], sum; uint16_t t, d; uint8_t i;
    if (!prof_on) return;
    t = ticks(); d = (uint16_t)(t - prof_t); prof_t = t; prof_[k] += d;
    if (k) { n[k] = d; sum += d; return; }
    if (sum > 1150) prof_over++;
    if (sum > prof_peak) { prof_peak = sum; for (i = 0; i < PROFS; i++) prof_max[i] = n[i]; }
    sum = 0; for (i = 0; i < PROFS; i++) n[i] = 0;
}
static void flush(void)
{
    uint16_t t = 0;
    if (prof_on) { t = ticks(); prof_out += on; }
    if (on) mos_puts((char *)out, on, 0);
    on = 0;
    if (prof_on) prof_wait += (uint16_t)(ticks() - t);
}
/* The VDP picks single commands off the serial line at about 250 us each, and a snowy
 * picture has 60 of them. So wrap the picture into one buffer, which it reads in one go,
 * and let it run that from memory. */
static void send_picture(void)
{
    static uint8_t head[14] = {23, 0, 0xA0, 0xF8, 4, 2, 23, 0, 0xA0, 0xF8, 4, 0}, call[6] = {23, 0, 0xA0, 0xF8, 4, 1};   /* buffer 0x4F8: clear, write, call */
    uint16_t t = 0;
    if (on < 40) { flush(); return; }
    if (prof_on) { t = ticks(); prof_out += on; }
    head[12] = (uint8_t)on; head[13] = (uint8_t)(on >> 8);
    mos_puts((char *)head, 14, 0); mos_puts((char *)out, on, 0); mos_puts((char *)call, 6, 0); on = 0;
    if (prof_on) prof_wait += (uint16_t)(ticks() - t);
}
static void b1(uint8_t v) { if (on >= sizeof out - 1) flush(); out[on++] = v; }
static void vdu(uint8_t n, const uint8_t *p) { if (on + n >= sizeof out) flush(); memcpy(out + on, p, n); on += n; }
static void w2(int v) { vdu(2, (const uint8_t *)&v); }
#define V(...) do { const uint8_t v_[] = {__VA_ARGS__}; vdu(sizeof v_, v_); } while (0)

/* ---- helpers ---------------------------------------------------------- */
static uint16_t seed = 0xACE1;
static uint16_t rnd(void) { seed ^= seed << 7; seed ^= seed >> 9; seed ^= seed << 8; return seed; }
static uint16_t rn(uint16_t n) { return rnd() % n; }
static const int8_t SIN64[64] = {0,12,25,37,49,60,71,81,90,98,106,112,117,122,125,126,127,126,125,122,117,112,106,98,90,81,71,60,49,37,25,12,
 0,-12,-25,-37,-49,-60,-71,-81,-90,-98,-106,-112,-117,-122,-125,-126,-127,-126,-125,-122,-117,-112,-106,-98,-90,-81,-71,-60,-49,-37,-25,-12};
static int sn(int a, int r)                  /* SIN64 * r / 127 without the slow division; |r| <= 128 */
{
    int8_t q = SIN64[a & 63]; bool neg = q < 0; union { uint24_t v; uint8_t b[3]; } u;
    if (neg) q = (int8_t)-q;
    if (r < 0) { r = -r; neg = !neg; }
    u.v = (uint24_t)q * (uint24_t)r * 516 + 512;
    return neg ? -(int)u.b[2] : (int)u.b[2];
}
/* parabola of height h over n steps */
static uint8_t RX;                          /* random byte of the scene that is running */
static bool MIR;                            /* scene runs mirrored, right to left */
static int hop(int t, int n, int h) { return 4 * h * t / n * (n - t) / n; }

/* ---- sprites ---------------------------------------------------------- */
enum {
    SP_XS = 0, SP_CLF = 7, SP_CLN = 9, SP_MT = 11, SP_CUTA = 15, SP_CUTB, SP_CUTM, SP_STAR, SP_MINI, SP_RK, SP_BURST = SP_RK + 3,
    SP_TRAIN = SP_BURST + 3, SP_XB = SP_TRAIN + 4, SP_CUTV = SP_XB + 3, SP_TS, SP_CS = SP_TS + 4,
    SP_EYES = SP_CS + 5, SP_YETI = SP_EYES + 3, SP_DOE, SP_MID1, SP_MID2,
    SP_CAT, SP_DOOR, SP_VEND, SP_STEAM, SP_GIFT = SP_STEAM + 2, SP_SNOWMAN = SP_GIFT + 6, SP_ROBIN, SP_KID, SP_COW, SP_BEAM, SP_UFO,
    SP_G1, SP_G2, SP_HOLD, SP_HOLD2, SP_CUP, SP_SLED, SP_LAMP, SP_BALL, SP_CLUMP = SP_BALL + 2, SP_WIZ, SP_PUFF, SP_XY, SP_SNOWLATE = SP_XY + 7, SP_SIGN, SP_PENG, SP_FOX, SP_HARE, SP_XF, SP_XV = SP_XF + 7, SP_SIGN2 = SP_XV + 6, SP_PEEK, SP_LEFT, SP_RIGHT,
    SP_OWL, SP_SQ, SP_ACORN,
    SP_SPARK, SP_DEER = SP_SPARK + 8, SP_SLEIGH = SP_DEER + 4, SP_DROP, SP_LET = SP_DROP + 2, SP_FL = SP_LET + 16, SP_N = SP_FL + 40
};
typedef struct { uint8_t vis, ovis, f, of; int16_t x, y, ox, oy; } Spr;
static Spr S[SP_N];
static uint8_t seen[SP_N], nseen;            /* the visible sprites of this picture, lowest first; masks not included */
static void put(uint8_t i, uint8_t f, int x, int y) { Spr *s = &S[i]; s->x = x; s->y = y; s->f = f; s->vis = 1; }
static void hide(uint8_t i) { S[i].vis = 0; }
static void hideN(uint8_t i, uint8_t n) { while (n--) S[i++].vis = 0; }
static void masks(void);
/* The VDP builds every scanline just in time. Measured on the real machine: about 220
 * sprite pixels per line are fine with 110 active sprites, about 140 with 170; a little
 * more smears the picture, a lot more stalls the VDP. So add up the lines and let the
 * snowflakes stay away from the crowded ones. */
static uint16_t base_[SP_N]; static int16_t load_[31]; static int worst;
static void size(uint8_t i, uint8_t *w, uint8_t *h);
static bool fast;                            /* the VDP runs the patched firmware (vdp/) */
static int limit(uint8_t act) { return 360 - act * 5 / 4; }
static uint8_t weigh;                        /* -l: note the line load of every scene */
static const uint8_t MASK[6] = {SP_MID1, SP_MID2, SP_LEFT, SP_RIGHT, SP_SIGN, SP_SIGN2};
static void budget(uint8_t act)
{
    int lim = limit(act); uint8_t i, j, w, h; Spr *s;
    memset(load_, 0, sizeof load_);
    for (j = 0; j < nseen + 6; j++) {
        int a, b, k, x, r, v;
        i = j < 6 ? MASK[j] : seen[j - 6]; s = &S[i]; if (!s->vis) continue;
        size(i, &w, &h); x = s->x; r = x + w; a = s->y; b = a + h - 1;
        if (x < 0) x = 0;
        if (r > 320) r = 320;
        if (r <= x || b < 0 || a > 239) continue;
        r -= x; a = a < 0 ? 0 : a >> 3; b = b > 239 ? 29 : b >> 3;
        if (i >= SP_FL) { for (k = a; k <= b && load_[k] + r <= lim; k++) {} if (k <= b) { s->vis = 0; continue; } }
        for (k = a; k <= b; k++) { v = load_[k] += r; if (i < SP_FL && v - lim > worst) worst = v - lim; }
    }
}
static void sprites_out(void)
{
    static uint8_t act = SP_N, calm; uint8_t i, top = 0; Spr *s = S;
    for (i = 0; i < 6; i++) hide(MASK[i]);
    for (nseen = 0, i = 0; i < SP_N; i++, s++) if (s->vis) seen[nseen++] = i;
    masks(); s = S;
    if (nseen) top = seen[nseen - 1];
    top = top < SP_SPARK ? SP_SPARK : top < SP_FL ? SP_FL : (uint8_t)(SP_FL + ((top - SP_FL) / 8 + 1) * 8);    /* the VDP looks at every active sprite on every line */
    if (top > act) { act = top; V(23, 27, 7, act); calm = 0; }
    else if (top < act && ++calm > 100) { act = top; V(23, 27, 7, act); calm = 0; }
    if ((top > SP_FL && !fast) || weigh) budget(act);             /* only flakes ever have to make room */
    for (i = 0; i < SP_N; i++, s++) {
        bool mv, fr; uint8_t *o;
        if (!s->vis) {
            if (s->ovis) { V(23, 27, 4, i, 23, 27, 12); s->ovis = 0; }
            continue;
        }
        mv = s->x != s->ox || s->y != s->oy; fr = s->f != s->of;
        if (!mv && !fr && s->ovis) continue;
        if (on > sizeof out - 20) flush();
        o = out + on; o[0] = 23; o[1] = 27; o[2] = 4; o[3] = i; o += 4;
        if (fr) { o[0] = 23; o[1] = 27; o[2] = 10; o[3] = s->of = s->f; o += 4; }
        if (mv) { o[0] = 23; o[1] = 27; o[2] = 13; memcpy(o + 3, &s->x, 4); memcpy(&s->ox, &s->x, 4); o += 7; }
        if (!s->ovis) { o[0] = 23; o[1] = 27; o[2] = 11; s->ovis = 1; o += 3; }
        on = (uint24_t)(o - out);
    }
}

/* ---- loading ---------------------------------------------------------- */
#define B_ART 0x100
#define B_BG 0x400
#define B_OCC 0x410                 /* live bitmaps, snowed on */
#define B_OCC0 0x420                /* pristine copies */
#define B_SND 0x500
#define B_BLANK 0x4F0
static uint8_t probe_;
static uint8_t io[1024];
static void upload(uint8_t fh, int buf, uint24_t len)
{
    V(23, 0, 0xA0); w2(buf); b1(2);
    while (len) {
        uint24_t n = len > sizeof io ? sizeof io : len, k;
        mos_fread(fh, (char *)io, n);
        V(23, 0, 0xA0); w2(buf); b1(0); w2((int)n);
        for (k = 0; k < n; k++) b1(io[k]);
        flush(); len -= n;
    }
    V(23, 0, 0xA0); w2(buf); b1(14);
}
static void bitmap(int buf, int w, int h) { V(23, 27, 0x20); w2(buf); V(23, 27, 0x21); w2(w); w2(h); b1(1); }
static void sprite(uint8_t id, int buf, uint8_t n)
{
    base_[id] = (uint16_t)buf; V(23, 27, 4, id, 23, 27, 5);
    while (n--) { V(23, 27, 0x26); w2(buf); buf++; }
    V(23, 27, 13); w2(0); w2(300); V(23, 27, 12, 23, 27, 19);
    memset(&S[id], 0, sizeof(Spr)); S[id].oy = 300;
}
static void pool(uint8_t id, uint8_t n)      /* sprites that can show any frame of the second cast */
{
    uint8_t i, k;
    for (i = 0; i < n; i++) { sprite(id + i, B_ART + xfr[0], 1); base_[id + i] = 0; for (k = 1; k < XF_COUNT; k++) { V(23, 27, 0x26); w2(B_ART + xfr[k]); } }
}
static void size(uint8_t i, uint8_t *w, uint8_t *h)
{
    uint16_t b = base_[i];
    if (b >= B_OCC) { b -= B_OCC; *w = (uint8_t)occ_box[b][2]; *h = (uint8_t)occ_box[b][3]; return; }
    b = b ? (uint16_t)(b - B_ART + S[i].f) : xfr[S[i].f]; *w = art_dim[b][0]; *h = art_dim[b][1];
}
static uint8_t *snow, *mus;
static const char *DIRS[2] = {"", "/xmas/"};
static uint8_t open(const char *n)
{
    char p[32]; uint8_t i, f;
    for (i = 0; i < 2; i++) { strcpy(p, DIRS[i]); strcat(p, n); f = mos_fopen(p, FA_READ); if (f) return f; }
    return 0;
}
static void bar(int pct) { V(18, 0, 15, 25, 4); w2(60); w2(130); V(25, 101); w2(61 + pct * 2); w2(135); flush(); }
/* Which firmware is it? Crowd every line with invisible sprites and time a little job:
 * the stock VDP reads each of their pixels and slows down six times. */
static void probe_vdp(void)
{
    uint8_t i; uint32_t a; uint16_t n; uint24_t k = 64 * 48;
    V(23, 0, 0xA0); w2(B_BLANK); b1(2); V(23, 0, 0xA0); w2(B_BLANK); b1(0); w2((int)k); while (k--) b1(0);
    bitmap(B_BLANK, 64, 48);
    for (i = 0; i < 25; i++) { sprite(SP_FL + i, B_BLANK, 1); V(23, 27, 13); w2(i % 5 * 64); w2(i / 5 * 48); V(23, 27, 11); }
    V(23, 27, 7, SP_N); flush(); waitvblank(); waitvblank(); a = getsysvar_time();
    for (n = 0; n < 400; n++) { V(25, 69); w2(n % 320); w2(239); }
    V(31, 9, 0, 23, 0, 0x82); flush(); n = 200; while (n-- && getsysvar_cursorX() != 9) waitvblank();
    probe_ = (uint8_t)((getsysvar_time() - a) / 2); fast = probe_ < 30;
    for (i = 0; i < 25; i++) V(23, 27, 4, SP_FL + i, 23, 27, 12);
    flush();
}
#define ART(a, n) B_ART + A_##a, n
static bool load(void)
{
    uint8_t f; int i; uint16_t s;
    if (!(f = open("scene.dat"))) return false;
    V(17, 15, 31, 9, 13); { const char *t = "Es weihnachtet sehr ..."; while (*t) b1((uint8_t)*t++); }
    bar(2); upload(f, B_BG, 76800UL); bitmap(B_BG, 320, 240); bar(25);
    for (i = 0; i < OCC_COUNT; i++) {
        int n = occ_box[i][2] * occ_box[i][3];
        upload(f, B_OCC + i, n); bitmap(B_OCC + i, occ_box[i][2], occ_box[i][3]);
        V(23, 0, 0xA0); w2(B_OCC0 + i); b1(26); w2(B_OCC + i); w2(-1);        /* keep a clean copy */
    }
    mos_fclose(f); bar(35);
    if (!(f = open("art.dat"))) return false;
    for (i = 0; i < ART_COUNT; i++) {
        upload(f, B_ART + i, (uint24_t)art_dim[i][0] * art_dim[i][1]); bitmap(B_ART + i, art_dim[i][0], art_dim[i][1]);
        if (!(i & 7)) bar(35 + i / 8);
    }
    mos_fclose(f); bar(55);
    if (!(f = open("sound.dat"))) return false;
    for (i = 0; i < I_COUNT; i++) {
        upload(f, B_SND + i, snd_dim[i][0]);
        V(23, 0, 0x85, 0, 5, 2); w2(B_SND + i); b1(snd_dim[i][1] ? 16 : 0);
        if (snd_dim[i][1]) { V(23, 0, 0x85, 0, 5, 4); w2(B_SND + i); w2(snd_dim[i][1]); }
        bar(55 + i * 2);
    }
    mos_fclose(f);
    snow = malloc(SNOW_BYTES); mus = malloc(MUSIC_BYTES);
    if (!snow || !mus) return false;
    if (!(f = open("music.dat"))) return false;
    mos_fread(f, (char *)mus, MUSIC_BYTES); mos_fclose(f); bar(85);
    if (!(f = open("snow.dat"))) return false;
    mos_fread(f, (char *)snow, SNOW_BYTES); mos_fclose(f); bar(100);

    V(23, 0, 0xF8, 2, 0, 1, 0);                                               /* allow hardware sprites */
    for (i = 0; i < 2; i++) sprite(SP_CLF + i, B_ART + A_CLOUDF + i % 3, 1);
    for (i = 0; i < 2; i++) sprite(SP_CLN + i, B_ART + A_CLOUDN + i % 3, 1);
    sprite(SP_MT, ART(MLOCO, 2)); for (i = 1; i < 4; i++) sprite(SP_MT + i, B_ART + A_MWAGON + i - 1, 1);
    sprite(SP_CUTA, B_OCC + 5, 1); sprite(SP_CUTB, B_OCC + 6, 1); sprite(SP_CUTM, B_OCC + 7, 1); sprite(SP_CUTV, B_OCC + 4, 1);
    sprite(SP_STAR, ART(STAR, 1)); sprite(SP_MINI, ART(MINI, 2));
    for (i = 0; i < 3; i++) { sprite(SP_RK + i, ART(ROCKET, 1)); sprite(SP_BURST + i, B_ART + A_BURST + i * 4, 4); }
    sprite(SP_TRAIN, ART(LOCO, 1)); for (i = 1; i < 4; i++) sprite(SP_TRAIN + i, B_ART + A_WAGON + i - 1, 1);
    for (i = 0; i < 4; i++) sprite(SP_TS + i, ART(SMOKE, 4));
    for (i = 0; i < 5; i++) sprite(SP_CS + i, ART(SMOKE, 5));
    sprite(SP_EYES, ART(EYES, 2)); sprite(SP_EYES + 1, ART(EYES, 2)); sprite(SP_EYES + 2, ART(EYESR, 2));
    sprite(SP_YETI, ART(YETI, 2)); sprite(SP_DOE, ART(DOE, 1));
    sprite(SP_SIGN, B_OCC + 8, 1); sprite(SP_SIGN2, B_OCC + 8, 1);
    sprite(SP_MID1, B_OCC, 1); sprite(SP_MID2, B_OCC + 1, 1); sprite(SP_LEFT, B_OCC + 2, 1); sprite(SP_RIGHT, B_OCC + 3, 1);
    sprite(SP_CAT, ART(CAT, 2)); sprite(SP_VEND, ART(VENDOR, 2)); sprite(SP_DOOR, ART(DOOR, 2)); sprite(SP_CUP, ART(CUP, 2)); sprite(SP_STEAM, ART(SMOKE, 3)); sprite(SP_STEAM + 1, ART(SMOKE, 3));
    for (i = 0; i < 6; i++) sprite(SP_GIFT + i, B_ART + A_GIFT + (i & 3), 1);
    sprite(SP_SNOWMAN, ART(SNOWMAN, 5)); sprite(SP_SNOWLATE, ART(SNOWMAN, 5)); sprite(SP_ROBIN, ART(ROBIN, 3)); sprite(SP_KID, ART(KID, 1)); sprite(SP_PENG, ART(PENGUIN, 5));
    sprite(SP_COW, ART(COW, 2)); sprite(SP_BEAM, ART(BEAM, 2)); sprite(SP_UFO, ART(UFO, 2)); sprite(SP_FOX, ART(FOX, 5)); sprite(SP_HARE, ART(HARE, 3));
    /* gnome frames: 0-2 walk, 3 throw, 4-6 fallen, 7-8 hat, 9-10 shovel */
    sprite(SP_G1, ART(GNOME, 3)); V(23, 27, 0x26); w2(B_ART + A_GTHROW);
    for (i = 0; i < 3; i++) { V(23, 27, 0x26); w2(B_ART + A_GFALL + i); }
    for (i = 0; i < 2; i++) { V(23, 27, 0x26); w2(B_ART + A_GHAT + i); }
    for (i = 0; i < 2; i++) { V(23, 27, 0x26); w2(B_ART + A_SHOVEL + i); }
    sprite(SP_G2, ART(GNOME2, 3)); V(23, 27, 0x26); w2(B_ART + A_GTHROW2);
    sprite(SP_HOLD, ART(GIFT, 4)); for (i = 0; i < 2; i++) { V(23, 27, 0x26); w2(B_ART + A_GANGRY + i); }
    for (i = 0; i < 2; i++) { V(23, 27, 0x26); w2(B_ART + A_TOY + i); }               /* hold: 0-3 gift, 4-5 stars, 6-7 toys */
    sprite(SP_HOLD2, ART(GIFT, 4)); for (i = 0; i < 2; i++) { V(23, 27, 0x26); w2(B_ART + A_GANGRY + i); } for (i = 0; i < 2; i++) { V(23, 27, 0x26); w2(B_ART + A_TOY + i); }
    sprite(SP_SLED, ART(SLED, 1)); sprite(SP_LAMP, ART(LANTERN, 2));
    sprite(SP_BALL, ART(BALL, 2)); sprite(SP_BALL + 1, ART(BALL, 2)); sprite(SP_CLUMP, ART(CLUMP, 2));
    sprite(SP_WIZ, ART(WIZARD, 2)); sprite(SP_PUFF, ART(PUFF, 3)); sprite(SP_OWL, ART(OWL, 4)); sprite(SP_SQ, ART(SQUIRREL, 2));
    sprite(SP_PEEK, B_ART + A_HARE + 2, 1); sprite(SP_ACORN, ART(ACORN, 1));
    for (i = 0; i < 8; i++) sprite(SP_SPARK + i, ART(SPARK, 4));
    for (i = 0; i < 16; i++) sprite(SP_LET + i, B_ART + A_LETTERS + i, 1);
    for (i = 0; i < 3; i++) sprite(SP_DEER + i, ART(DEER, 4));
    sprite(SP_DEER + 3, ART(RUDI, 4)); sprite(SP_SLEIGH, ART(SLEIGH, 2)); sprite(SP_DROP, ART(DROP, 4)); sprite(SP_DROP + 1, ART(DROP, 4));
    probe_vdp();
    for (i = 0; i < 40; i++) sprite(SP_FL + i, i < 14 ? B_ART + A_FDOT : i < 26 ? B_ART + A_FDOT + 1 : i < 34 ? B_ART + A_F2 + (i & 1) : i < 38 ? B_ART + A_F3 + (i & 1) : B_ART + A_F4 + (i & 1), 1);
    pool(SP_XS, 7); pool(SP_XB, 3); pool(SP_XY, 7); pool(SP_XF, 7); pool(SP_XV, 6);
    V(23, 27, 7, SP_N); flush();
    for (s = 3; s < 14; s++) V(23, 0, 0x85, (uint8_t)s, 8);
    for (s = 0; s < 14; s++) {
        uint8_t c = (uint8_t)s, in = c >= 8 && c <= 10 ? I_HARP : c == 11 ? I_JING : I_BELL;
        V(23, 0, 0x85, c, 10);
        if (c == 1 || c == 2) { V(23, 0, 0x85, c, 4, 1, 23, 0, 0x85, c, 6, 1); w2(8); w2(260); b1(45); w2(90); }
        else if (c >= 3 && c <= 11) { V(23, 0, 0x85, c, 4, 8); w2(B_SND + in); if (c < 11) { V(23, 0, 0x85, c, 6, 1); w2(0); w2(0); b1(127); w2(110); } }
    }
    flush();
    return true;
}

/* ---- sound ------------------------------------------------------------ */
static void note(uint8_t ch, uint8_t vol, uint16_t hz, uint16_t ms) { V(23, 0, 0x85, ch, 0, vol); w2(hz); w2(ms); }
static void sfx(uint8_t id, uint8_t vol)
{
    static uint8_t c; uint8_t ch = (uint8_t)(12 + (c ^= 1));
    V(23, 0, 0x85, ch, 10, 23, 0, 0x85, ch, 4, 8); w2(B_SND + id);
    note(ch, vol, 440, (uint16_t)((uint24_t)snd_dim[id][0] * 1000 / 16384));
}
static uint8_t song, music_on = 1; static uint16_t mpos; static int mt;
static void music(int dt)
{
    const uint8_t *e;
    if (!music_on) return;
    mt += dt;
    while (mpos < song_dim[song][1]) {
        e = mus + (uint24_t)(song_dim[song][0] + mpos) * 8;
        if ((e[0] | e[1] << 8) > mt) break;
        note(e[2], e[3], (uint16_t)(e[4] | e[5] << 8), (uint16_t)(e[6] | e[7] << 8)); mpos++;
    }
    if (mt > (int)song_dim[song][2]) { song = (uint8_t)((song + 1) % SONGS); mpos = 0; mt = -40; }
}
static void next_song(void) { uint8_t c; for (c = 1; c < 12; c++) V(23, 0, 0x85, c, 2, 0); song = (uint8_t)((song + 1) % SONGS); mpos = 0; mt = -20; }

/* ---- snow cover ------------------------------------------------------- */
static uint8_t gc = 255;                     /* current graphics colour */
static void dot(uint8_t c, int x, int y) { if (c != gc) { V(18, 0, c); gc = c; } V(25, 69); w2(x); w2(y); }
static const uint8_t *sp_; static uint8_t step_; static uint32_t runs_; static uint16_t acc_;
static uint32_t snow_frames = 138000UL;      /* frames of snowfall from bare to buried; a full
                                              * round takes about an hour with the clear spells */
static uint32_t snow_f;                      /* frames of snowfall so far */
static void snow_reset(void) { sp_ = snow; step_ = 0; runs_ = 0; acc_ = 0; snow_f = 0; }
static bool snow_run(void)
{
    uint8_t h, c, n, l; int x, y;
    if (step_ >= 72 || runs_ >= SNOW_RUNS) return false;      /* rounding asks for a few runs more than there are */
    while (!(h = *sp_)) { if (step_ >= 72) return false; sp_++; if (++step_ >= 72) return false; }
    n = h >> 5; l = h & 15; c = sp_[1]; sp_ += 2; runs_++;
    while (n--) {
        x = sp_[0] + ((h & 16) ? 256 : 0); y = sp_[1]; sp_ += 2;
        if (!l) dot(c, x, y);
        else { V(23, 0, 0xA0); w2(B_OCC + l - 1); V(5, 2); w2(y * occ_box[l - 1][2] + x); b1(c); }
    }
    return true;
}
static uint8_t prog;                         /* 0..100 */
static void snowfall(int dt)
{
    /* spread evenly by time, not by step, so the cover grows without jumps */
#define f snow_f
    static uint32_t o; uint32_t want; uint8_t guard = 24;
    if (o != snow_frames) { if (o) f = f / 64 * (snow_frames / 64) / (o / 64) * 64; o = snow_frames; }   /* new pace, same depth */
    f += dt; want = f >= snow_frames ? SNOW_RUNS : (uint32_t)(f * (SNOW_RUNS / 64) / (snow_frames / 64));
    while (runs_ < want && guard--) if (!snow_run()) break;
    prog = (uint8_t)(runs_ / (SNOW_RUNS / 100 + 1));
}
#undef f
static int lift(void) { return prog < 25 ? 0 : (prog - 25) / 13; }   /* feet follow the rising blanket */

static void dissolve(void)                   /* bring in the bare landscape tile by tile */
{
    uint16_t i, k = 137; uint8_t o;
    for (i = 0; i < 300; i++) {
        int x, y; k = (k + 187) % 300; x = k % 20 * 16; y = k / 20 * 16;
        V(24); w2(x); w2(y + 15); w2(x + 15); w2(y);
        V(23, 27, 0x20); w2(B_BG); V(25, 237); w2(0); w2(0);
        if (i % 5 == 4) { flush(); waitvblank(); }
    }
    V(26); gc = 255;
    for (o = 0; o < OCC_COUNT; o++) {
        int n = occ_box[o][2] * occ_box[o][3];
        V(23, 0, 0xA0); w2(B_OCC + o); V(5, 0xE2); w2(0); w2(n); w2(B_OCC0 + o); w2(0);
    }
    flush(); snow_reset();
}

/* ---- flakes ----------------------------------------------------------- */
typedef struct { int16_t x, y; int8_t vx; uint8_t vy, ph; } Flake;   /* 1/16 pixel */
#define FN 40
static Flake fl[FN]; static int wind, gust;
static uint8_t on_[FN];                      /* flake is in the air */
/* Weather: clouds draw in, it snows, it stops, the sky clears. */
enum { CLEAR, GATHER, SNOWING, EASING, PARTING };
static uint8_t weather = CLEAR; static uint8_t quick; static int wtime = 1500, amount;      /* amount 0..256: how hard it snows */
static int16_t cx[4]; static uint8_t cv[4];                          /* clouds, 1/8 pixel */
static bool dry(void) { return weather == CLEAR; }
static void flakes_init(void)
{
    uint8_t i;
    for (i = 0; i < FN; i++) {
        Flake *f = &fl[i]; f->ph = (uint8_t)rnd(); on_[i] = 0;
        f->x = rn(340) * 16; f->y = rn(250) * 16; f->vy = (uint8_t)(i < 14 ? 5 + rn(2) : i < 26 ? 9 + rn(3) : i < 34 ? 16 + rn(5) : i < 38 ? 26 + rn(7) : 42 + rn(10)); f->vx = 0;
    }
    for (i = 0; i < 4; i++) { cx[i] = 330 * 8; cv[i] = 0; }
}
static void clouds(int dt)
{
    uint8_t i;
    if ((wtime -= dt) <= 0) switch (weather) {
    case CLEAR: weather = GATHER; wtime = 700; for (i = 0; i < 4; i++) if (!cv[i]) { cx[i] = -(int)(i < 2 ? 100 + i * 260 : 200 + (i - 2) * 280) * 8; cv[i] = 1; } break;
    case GATHER: weather = SNOWING; wtime = quick ? 1500 : 18000 + rn(10000); break;
    case SNOWING: weather = EASING; wtime = 420; break;
    case EASING: weather = PARTING; wtime = 900; break;
    default: weather = CLEAR; wtime = quick ? 500 : 8000 + rn(6000); break;
    }
    if (weather == SNOWING) { if (amount < 256) amount += dt; } else if (weather != GATHER && amount > 0) amount -= dt;
    if (weather == GATHER && wtime < 330 && amount < 90) amount += dt;            /* the first few flakes */
    if (amount > 256) amount = 256;
    if (amount < 0) amount = 0;
    for (i = 0; i < 4; i++) {
        bool n = i >= 2; int sp, span = n ? 560 * 8 : 520 * 8, y;   /* the layers share no scanline */
        if (!cv[i]) { hide(SP_CLF + i); continue; }
        sp = n ? 4 + wind / 5 : 2 + wind / 10;                /* near clouds drift twice as fast */
        if (weather == GATHER) sp += n ? 3 : 2;
        if (weather == PARTING) sp += n ? 5 : 3;
        cx[i] += sp * dt;
        if (cx[i] > 322 * 8) { if (weather >= EASING) { cv[i] = 0; hide(SP_CLF + i); continue; } cx[i] -= span; }
        y = n ? -14 + (i * 3 & 3) : 26 + (i * 5 & 3);
        put(SP_CLF + i, 0, cx[i] >> 3, y);
    }
}
static void flakes(uint16_t t, int dt)
{
    uint8_t i; int g;
    if (gust > 0) gust -= dt;
    g = gust > 0 ? (gust > 60 ? 52 : gust * 52 / 60) : 0;
    wind += (g + 2 + sn(t >> 4, 9) - wind) / 8 + (g > wind) - (g < wind && wind > 9);
    static uint8_t odd; static int dt0; int now = dt, both = dt + dt0; dt0 = dt; odd ^= 1;
    for (i = 0; i < FN; i++) {                                /* the far ones are slow: every other picture will do */
        if (i < 26) { if ((i & 1) == odd) continue; dt = both; } else dt = now;
        Flake *f = &fl[i]; int w = 340 * 16, h = 252 * 16;
        uint8_t id = (uint8_t)(SP_FL + i);
        if (!on_[i] && !amount) continue;
        f->x += (wind * f->vy * 11 / 256 + sn((t >> 1) + f->ph, 2 + f->vy / 5)) * dt; f->y += f->vy * dt;
        if (f->y > h) {                                       /* landed: the next one only while it snows */
            f->y -= h; f->x = rn(340) * 16;
            on_[i] = (int)rn(230) < amount;
        }
        while (f->x > w) f->x -= w;
        while (f->x < 0) f->x += w;
        if (on_[i]) put(id, 0, (f->x >> 4) - 12, (f->y >> 4) - 12); else hide(id);
    }
}

/* The four big firs are part of the picture; their sprites only step in
 * while an actor is behind them. */
static void masks(void)
{
    static const uint8_t T4[4] = {SP_MID1, SP_MID2, SP_LEFT, SP_RIGHT}; uint8_t k, i, j;
    for (k = 0; k < 4; k++) {
        int x = occ_box[k][0], y = occ_box[k][1], r = x + occ_box[k][2], b = y + occ_box[k][3]; bool on = false;
        for (j = 0; j < nseen && (i = seen[j]) < T4[k]; j++) { Spr *s = &S[i]; if (i >= SP_TRAIN && s->x < r && s->x > x - 34 && s->y < b && s->y > y - 32 && !(i >= SP_CAT && i <= SP_STEAM + 1)) { on = true; break; } }
        if (on) put(T4[k], 0, x, y); else hide(T4[k]);
    }
    {   /* The signpost: whoever stands higher up the picture than its posts is behind it. */
        int x = occ_box[8][0], y = occ_box[8][1], r = x + occ_box[8][2]; uint8_t back = 0, front = 255;
        for (j = 0; j < nseen && (i = seen[j]) < SP_SIGN2; j++) {
            Spr *s = &S[i];
            uint8_t w = 14, h = 17; bool man = i == SP_SNOWMAN || i == SP_SNOWLATE;
            if (i < SP_SNOWMAN || s->x >= r || s->y >= 214 || (i >= SP_BEAM && i <= SP_UFO) || (i >= SP_HOLD && i <= SP_PUFF && i != SP_WIZ)) continue;
            if (man) { w = 28; h = 39; }
            else if ((i >= SP_XY && i < SP_SNOWLATE) || i >= SP_XF) { w = art_dim[xfr[s->f]][0]; h = art_dim[xfr[s->f]][1]; if (h < 12) continue; }
            if (s->x + w <= x || s->y + h <= y) continue;
            if (s->y + h < 215) back = i; else if (front == 255) front = i;
        }
        i = back > SP_SIGN ? SP_SIGN2 : SP_SIGN;
        if (back && front > i) put(i, 0, x, y); else hide(i);
        hide(i == SP_SIGN ? SP_SIGN2 : SP_SIGN);
    }
}

/* ---- things that are always going on ---------------------------------- */
static int8_t sm_x, sm_y;                    /* where the snowman has wandered off to */
static uint8_t gifts, owl_mood, hat_up, party; static uint16_t T;
static uint16_t refill = REFILL;                             /* pixels of the path snowed shut again */
static bool wants_wine;
static const uint8_t LC[6] = {9, 11, 14, 13, 12, 10};
static void lights(void)                     /* a dozen lamps per picture: all at once would stall it */
{
    static uint8_t k, mode, at = 255; uint8_t i, n = 12;
    if (at == 255) {
        static uint16_t due; if ((int16_t)(T - due) < 0 && (uint16_t)(due - T) < 30) return;
        due = T + (party ? 6 : 24); at = 0; k++; if (!(k & 31)) mode = (uint8_t)rn(4);
    }
    for (; n && at < BULBS; n--, at++) {
        uint8_t c = 0; bool lit = true; i = at;
        switch (party ? 1 : mode) {
        case 0: c = LC[(uint8_t)(i + k / 4) % 6]; lit = (i + k) & 1; break;
        case 1: c = LC[(uint8_t)(i + k) % 6]; break;
        case 2: c = 11; lit = (uint8_t)(i + k) % 3 == 0; break;
        default: c = LC[bulb[i][1] / 9 % 6]; lit = (uint8_t)(bulb[i][1] / 9 + k) % 3 != 0; break;
        }
        c = lit ? c : 1;
        dot(c, bulb[i][0], bulb[i][1]); dot(c, bulb[i][0] + 1, bulb[i][1]);
        dot(lit ? 15 : c, bulb[i][0], bulb[i][1] - 1);
    }
    if (n < 12 || at < BULBS) return;
    { int q; uint8_t a = (k & 1) ? 15 : 11; for (q = -3; q <= 3; q++) { dot(a, 196 + q, 121); dot(a, 196, 121 + q); } dot(11, 195, 120); dot(11, 197, 120); dot(11, 195, 122); dot(11, 197, 122); }
    for (i = 0; i < SLIGHTS; i++) dot((i + k / 2) & 1 ? 11 : LC[(uint8_t)(i + k / 2) % 6], slight[i][0], slight[i][1]);
    at = 255;
}
static void ambient(void)
{
    uint8_t i; int l = lift();
    static uint8_t turn_; turn_ ^= 1;                         /* smoke and steam are slow: they take turns */
    if (turn_) for (i = 0; i < 5; i++) {                      /* chimney */
        int a = (T + i * 40) % 200; put(SP_CS + i, (uint8_t)(a / 41), 86 - a / 50 + sn(a / 3, 3) + wind * a / 90, 130 - a / 3 - a / 50);
    }
    { static int bl; if (bl) bl--; else if (!rn(170)) bl = 14; put(SP_CAT, bl > 0, 57, 172); }
    { static int m; static uint8_t f; if (m) m--; else { f = (uint8_t)rn(3); m = f == 1 ? 9 : 60 + rn(200); }
      if (owl_mood) { owl_mood--; put(SP_OWL, (T >> 3) & 1 ? 3 : 0, 284, 143 - lift() / 3 - ((T >> 3) & 1)); } else put(SP_OWL, f, 289, 143 - lift() / 3); }
    for (i = 0; i < gifts; i++) put(SP_GIFT + i, 0, 174 + i % 3 * 17 + (i > 2) * 7, 188 - l + (i > 2) * 5);
    if (prog > 30) {                                          /* the snowman grows by himself */
        uint8_t f = prog < 38 ? 0 : prog < 46 ? 1 : hat_up ? 4 : T % 300 < 12 ? 3 : 2;
        if (hat_up) hat_up--;
        i = SP_SNOWMAN;                                      /* is somebody passing behind him? */
        for (uint8_t k = SP_G1; k < SP_SNOWLATE; k++) if (S[k].vis && S[k].x > 188 + sm_x && S[k].x < 244 + sm_x && S[k].y + 17 < 212 - l) { i = SP_SNOWLATE; break; }
        put(i, f, 212 + sm_x, 172 - l + sm_y); hide(i == SP_SNOWMAN ? SP_SNOWLATE : SP_SNOWMAN);
    } else { hide(SP_SNOWMAN); hide(SP_SNOWLATE); }
    { static uint8_t dim = 255, beat; uint8_t b = (uint8_t)(T >> 5);   /* a star goes dim for a moment, then gets its colour back */
      if (b != beat) {
          beat = b;
          if (dim < STARS) { dot((uint8_t)star_px[dim][2], star_px[dim][0], star_px[dim][1]); dim = 255; }
          else { dim = (uint8_t)rn(STARS); dot(35, star_px[dim][0], star_px[dim][1]); }
      } }
    if (refill < REFILL && amount > 100) {                    /* new snow closes the shovelled path */
        const uint8_t *p = refill_px[refill++]; dot(p[2], p[0], p[1]);
    }
    put(SP_VEND, T % 190 < 9, 123 + (T % 900 > 700 ? sn(T / 4, 3) : 0), 171 - (T % 120 < 60));   /* the stall keeper */
    if (!turn_) for (i = 0; i < 2; i++) { int a = (T + i * 45) % 90; put(SP_STEAM + i, (uint8_t)(a / 31), 114 + sn(a / 3 + i * 9, 2), 171 - a / 5); }
}

static void mput(uint8_t id, uint8_t f, int x, int y, uint16_t art) { put(id, f, MIR ? 320 - x - art_dim[art + f][0] : x, y); }
/* ---- the gimmicks: each is a function of its own time ------------------ */
#define G(name) static bool name(int t)
static void spark(int x, int y) { static uint8_t k; if (MIR) x = 315 - x; k = (uint8_t)((k + 1) & 7); put(SP_SPARK + k, 1, x, y); }
static void sparks(void) { uint8_t i; for (i = 0; i < 8; i++) { Spr *s = &S[SP_SPARK + i]; if (s->vis && !(T & 7)) { s->y += 2; if (s->f == 1) s->f = 0; else if (s->f == 0) s->f = 2; else if (s->f == 2) s->f = 3; else s->vis = 0; } } }

static int drop_t[2] = {-1, -1};
static void drops(void)
{
    uint8_t i;
    for (i = 0; i < 2; i++) if (drop_t[i] >= 0) {
        int y = 70 + drop_t[i] / 2; put(SP_DROP + i, (uint8_t)((gifts + i) & 3), 178 + i * 18 + sn(drop_t[i] / 2, 9), y); drop_t[i]++;
        if (y > 178 - lift()) { drop_t[i] = -1; hide(SP_DROP + i); if (gifts < 6) gifts++; sfx(I_POP, 60); }
    }
}
G(g_santa)                                                   /* the big fly-past with banner */
{
    int x = t * 3 / 2 - 50, i;
#define PY(px) (46 + RX % 16 + sn((px) / 6 + t / 9, 13))
    if (t == 20) sfx(I_HOHO, 127);
    if (t == 230) { sfx(I_HOHO, 127); owl_mood = 120; hat_up = 100; }
    for (i = 0; i < 4; i++) put(SP_DEER + i, (uint8_t)((t / 5 + i) & 3), x + 44 + i * 25, PY(x + 44 + i * 25) + 1);
    put(SP_SLEIGH, (t / 60) & 1, x, PY(x));
    for (i = 0; i < 16; i++) {
        int lx = x - 24 - (15 - i) * 15 - (i < 5 ? 10 : 0); if (lx > -16 && lx < 320) put(SP_LET + i, 0, lx, 56 + RX % 16 + sn(lx / 5 - t / 3, 10)); else hide(SP_LET + i);
    }
    if (t % 9 == 0 && x < 330) spark(x - 2 + rn(14), PY(x) + 24 + rn(8));
    if (x > 180 && x < 183 && drop_t[0] < 0) { drop_t[0] = 0; sfx(I_WHOOSH, 80); }
    if (x > 230 && x < 233 && drop_t[1] < 0) drop_t[1] = 0;
    if (x > 590) { hideN(SP_DEER, 5); hideN(SP_LET, 16); return false; }
    return true;
}
G(g_moon) { int x; if (t == 0 && !dry()) return false; if (t == 0) sfx(I_JING, 70); x = t - 60; mput(SP_MINI, (t >> 3) & 1, x, 24 + RX % 24 + sn(t / 4, 5), A_MINI); if (x > 322) { hide(SP_MINI); return false; } return true; }
G(g_star) { if (!t && !dry()) return false; if (!t) sfx(I_MAGIC, 45); put(SP_STAR, 0, RX / 2 + t * 4, 4 + RX % 20 + t * 2); if (t > 34) { hide(SP_STAR); return false; } return true; }
G(g_train)                                                   /* viaduct first, then small in the mountains */
{
    uint8_t i; int x = 92 + t * 4 / 5;
    if (t == 30) sfx(I_WHISTLE, 60);
    if (x < 390) {
        put(SP_CUTV, 0, occ_box[4][0], occ_box[4][1]);
        put(SP_TRAIN, 0, x, 122); for (i = 1; i < 4; i++) { int wx = x + 1 - i * 17; if (wx > 86) put(SP_TRAIN + i, 0, wx, 123); else hide(SP_TRAIN + i); }
        for (i = 0; i < 4; i++) { int a = (t + i * 16) & 63, px = x + 14 - a; if (px > 117) put(SP_TS + i, (uint8_t)(a / 16), px, 119 - a / 5); else hide(SP_TS + i); }
        return true;
    }
    hideN(SP_TRAIN, 4); hide(SP_CUTV);
    t -= 460; if (t < 0) { hideN(SP_TS, 4); return true; }
    if (t == 0) sfx(I_WHISTLE, 25);
    x = 322 - t / 3;
    put(SP_CUTA, 0, occ_box[5][0], occ_box[5][1]); put(SP_CUTB, 0, occ_box[6][0], occ_box[6][1]); put(SP_CUTM, 0, occ_box[7][0], occ_box[7][1]);
    for (i = 0; i < 4; i++) { int c = x + i * 7; if ((c > 252 || c < 212) && c > 92) put(SP_MT + i, i == 0, c, 105); else if (c >= 246 || (c > 86 && c < 218)) put(SP_MT + i, i == 0, c, 105); else hide(SP_MT + i); }
    for (i = 0; i < 3; i++) { int a = (t + i * 20) % 60, c = x + a / 4; if ((c > 260 || c < 210) && c > 103) put(SP_TS + i, a / 30, c, 102 - a / 8); else hide(SP_TS + i); }
    if (x < 64) { hideN(SP_MT, 7); hideN(SP_TS, 4); return false; }
    return true;
}
G(g_yeti)
{
    int x = t < 60 ? 252 - t / 3 : t < 260 ? 232 : 232 + (t - 260) / 3, y = 158 - lift();
    put(SP_YETI, t > 90 && t < 230 && (t / 14 & 1), x, y); if (t == 90) sfx(I_BOING, 50);
    if (x > 253) { hide(SP_YETI); return false; } return true;
}
G(g_doe) { int x = t < 90 ? 256 - t / 4 : t < 330 ? 234 : 234 + (t - 330) / 3; put(SP_DOE, 0, x, 160 - lift() - (t > 150 && t < 170)); if (x > 258) { hide(SP_DOE); return false; } return true; }
G(g_fox)
{
    int sx = 60 + RX % 190, x = t < sx ? t - 10 : t < sx + 160 ? sx - 10 : t - 170, y = 217 + RX % 5;
    if (t < sx || t >= sx + 160) { mput(SP_FOX, (uint8_t)((t / 6) % 3), x, y - hop(t % 18, 18, 2), A_FOX); if (t % 9 == 0 && prog > 45) dot(35, MIR ? 316 - x : x + 4, y + 13 + (t / 9 & 1)); }
    else mput(SP_FOX, t % 80 < 8 ? 4 : 3, x + 3, y, A_FOX + 3);
    if (x > 322) { hide(SP_FOX); return false; } return true;
}
static uint8_t rider;
G(g_hare)                                                    /* sometimes with a gnome on his back */
{
    int x, h; if (!t) rider = !MIR && (RX & 1);
    x = 322 - t * 5 / 4; h = hop(t % 24, 24, 10);
    mput(SP_HARE, 1, x, 225 - h, A_HARE); S[SP_HARE].f = t % 24 > 3 && t % 24 < 21;
    if (rider) put(SP_G2, 1, x + 1, 214 - h - (t % 24 < 5));
    if (x < -14) { hide(SP_HARE); if (rider) hide(SP_G2); return false; } return true;
}
static int peek_x;
G(g_peek) { int u; if (!t) { peek_x = 90 + rn(100); if (prog > 45) sfx(I_POP, 45); } if (prog < 45) return false; u = t < 12 ? t : t < 110 ? 12 : 122 - t; put(SP_PEEK, 0, peek_x, 236 - u - hop(t < 12 ? t : 0, 12, 4)); if (t > 122) { hide(SP_PEEK); return false; } return true; }
G(g_squirrel)                                                /* runs along the fence, loses his acorn */
{
    int x = 60 + t / 2, y = (x < 98 ? 132 : 137) - lift() / 2 - hop(t % 14, 14, 3);
    if (x < 98) put(SP_SQ, 1, x, y); else if (x < 136) put(SP_SQ, 0, x, y); else if (t < 290) put(SP_SQ, t > 210, 136, 137 - lift() / 2); else if (t < 316) put(SP_SQ, 0, 136 + (t - 290), 137 - lift() / 2 + (t - 290) * 2);
    else { hide(SP_SQ); hide(SP_ACORN); return false; }
    if (t > 212) { int a = t - 212; put(SP_ACORN, 0, 148 + a / 5, a < 26 ? 142 + a * 2 : 194 - hop(a < 40 ? a - 26 : 0, 14, 5)); if (a == 26) sfx(I_POP, 40); }
    return true;
}
G(g_penguin)
{
    int a, x, y; uint8_t f;
    if (prog < 48) return false;
    t -= 130; if (t < 0 || t > 1280) { x = 272 + (t < 0 ? -t : t - 1280) / 2; put(SP_PENG, t < 0 ? 3 : 1, x, 201); if (t > 1400) { hide(SP_PENG); return false; } return true; }
    a = t / 5; x = 238 + sn(a + 16, 34); y = 201 + sn(a, 7);
    if (t % 400 > 250 && t % 400 < 310) { f = (uint8_t)((t / 5) & 3); if (f == 3) f = 3; }        /* pirouette */
    else if (t % 400 > 340) { f = 4; y += 5; } else f = sn(a, 9) > 0 ? 1 : 3;
    f = f == 4 ? 4 : f; put(SP_PENG, f, x, y);
    if (t % 6 == 0) dot(15, x + 5, y + 12);
    return true;
}
static uint8_t walk(int t) { return (uint8_t)((t / 7) & 3) == 3 ? 1 : (uint8_t)((t / 7) & 3); }
G(g_sled)                                                    /* gnome with lantern pulls a tree home */
{
    int x = 320 - t / 2, y = 219 - lift() / 2;
    put(SP_G1, walk(t), x, y - (walk(t) == 1)); put(SP_LAMP, (t / 9) & 1, x - 5, y + 6 + (walk(t) == 1)); put(SP_SLED, 0, x + 14, y + 9);
    if (x < -40) { hide(SP_G1); hide(SP_LAMP); hide(SP_SLED); return false; } return true;
}
G(g_fight)                                                   /* snowball fight, the snowman pays for it */
{
    int l = lift(), u = t % 80, y = 190 - l; uint8_t a = u < 14, b = u >= 40 && u < 54;
    if (prog < 40) return false;
    t -= 200; u = (t + 800) % 80; a = u < 14; b = u >= 40 && u < 54;
    if (t < 0 || t >= 320) { int q = t < 0 ? -t : t - 320; put(SP_G1, walk(t + 800), 118 - q * 2 / 3, y); put(SP_G2, walk(t + 800), 162 + q * 17 / 20, y + 1); hideN(SP_BALL, 2); if (q > 205) { hide(SP_G1); hide(SP_G2); return false; } return true; }
    put(SP_G1, a ? 3 : 1, 118, y - (b ? 0 : hop(u % 20, 20, 2))); put(SP_G2, b ? 3 : 1, 162, y + 1);
    if (u < 34) { put(SP_BALL, 0, 129 + u, y + 4 - hop(u, 34, 16)); if (u == 1) sfx(I_WHOOSH, 40); }
    else if (u < 42) { put(SP_BALL, 1, 161, y + 3); if (u == 34) sfx(I_CRUNCH, 80); } else hide(SP_BALL);
    if (u >= 40 && u < 74) {
        int v = u - 40; bool miss = t > 240;                 /* the last one flies too far the wrong way */
        put(SP_BALL + 1, 0, miss ? 170 + v * 3 / 2 : 160 - v, y + 4 - hop(v, 34, 18)); if (v == 33) { sfx(I_CRUNCH, 80); if (miss) { hat_up = 90; sfx(I_BOING, 90); } }
    } else if (u >= 74) put(SP_BALL + 1, 1, t > 240 ? 220 : 124, y + 3); else hide(SP_BALL + 1);
    return true;
}
G(g_slip)                                                    /* gnome on thin talent: the ice wins */
{
    if (prog < 48) return false;
    t -= 290; if (t < 0) { put(SP_G1, walk(t + 800), 176 + t * 2 / 3, 197 - lift() / 3); return true; }
    if (t < 90) put(SP_G1, walk(t), 176 + t / 3, 197 - lift() / 3);
    else if (t < 210) { int u = t - 90, x = 206 + u * 2 / 3 - u * u / 500; put(SP_G1, (uint8_t)(4 + (u / 7) % 3), x, 206 + (u < 12 ? -hop(u, 12, 9) : 0)); if (!u) sfx(I_BOING, 110); }
    else if (t < 330) { int u = t - 210; put(SP_G1, 5, 257, 203); put(SP_SPARK + 6, 1, 260 + sn(u, 9), 197 + sn(u + 16, 3)); put(SP_SPARK + 7, 0, 262 - sn(u, 9), 199 - sn(u + 16, 3)); }
    else if (t < 470) put(SP_G1, walk(t), 257 + (t - 330) / 2, 203 + (t - 330) / 6);
    else { hide(SP_G1); return false; }
    return true;
}
G(g_roof)                                                    /* roof avalanche */
{
    int y = 190 - lift();
    if (prog < 55) return false;
    t -= 44; if (t < 60) put(SP_G1, walk(t + 800), 30 + t, y); else if (t < 100) put(SP_G1, 1, 90, y);
    if (t >= 80 && t < 100) put(SP_CLUMP, 0, 89, 164 + (t - 80) * (t - 80) / 14);
    if (t == 80) sfx(I_WHOOSH, 90);
    if (t == 100) { sfx(I_CRUNCH, 127); put(SP_CLUMP, 1, 88, y + 12); }
    if (t >= 100 && t < 260) put(SP_G1, t % 40 < 30 ? 7 : 8, 90 + (t > 200 ? (t / 3 & 1) : 0), y + 9);
    if (t == 260) { sfx(I_POP, 110); hide(SP_CLUMP); }
    if (t >= 260 && t < 284) put(SP_G1, 1, 90, y - hop(t - 260, 24, 14));
    if (t >= 284 && t < 400) { put(SP_G1, walk(t * 2), 90 - (t - 284), y); put(SP_HOLD, 4, 94 - (t - 284), y - 5); }
    if (t >= 400) { hide(SP_G1); hide(SP_HOLD); return false; } return true;
}
G(g_thief)                                                   /* the present that changes hands */
{
    int y = 220 - lift() / 2, d; bool g2has;
    t -= 108;
    if (t < 150) { put(SP_G1, walk(t + 800), 40 + t / 2, y); put(SP_HOLD, 0, 41 + t / 2, y - 8); if (t > 23) put(SP_G2, walk(t), 100 - (150 - t) * 9 / 10, y + 1); return true; }
    d = t - 150; g2has = (d / 70) % 2 == 0;
    if (d % 70 == 0 && t < 430) sfx(I_POP, 90);
    if (t < 430) {
        int u = d % 70, dir = g2has ? 1 : -1, bx = g2has ? 112 : 182, r = u < 20 ? 0 : (u - 20) * 7 / 5; int run = bx + dir * r, ch = bx + dir * (r > 14 ? r - 14 : 0);
        put(g2has ? SP_G2 : SP_G1, walk(t * 2), run, y - (u < 12 ? hop(u, 12, 6) : 0)); put(g2has ? SP_G1 : SP_G2, u < 24 ? 1 : walk(t * 2), ch - dir * 6, y);
        put(SP_HOLD, 0, run + 1, y - 8 - (u < 12 ? hop(u, 12, 6) : 0)); return true;
    }
    d = t - 430;                                             /* ... and then it hops away on its own */
    put(SP_G1, 1, 108, y - hop(d % 16, 16, 3)); put(SP_G2, 1, 134, y - hop((d + 8) % 16, 16, 3));
    put(SP_HOLD, 0, 122 + d, y + 6 - hop(d % 20, 20, 12)); if (d % 20 == 0) sfx(I_BOING, 35);
    if (d > 90) { put(SP_G1, walk(d), 108 + (d - 90), y); put(SP_G2, walk(d + 9), 134 + (d - 90), y); }
    if (d > 310) { hide(SP_G1); hide(SP_G2); hide(SP_HOLD); return false; } return true;
}
G(g_shovel)                                                  /* clears the whole path, door to screen edge */
{
    static uint8_t s, slip; static int u; int x, y;
    if (!t) {
        if (prog < 60 || refill < REFILL * 3 / 4) return false;
        s = 0; u = -90; slip = (uint8_t)(3 + rn(5));
    }
    if (s >= N_STRIP) {                                      /* done: straight to the stall */
        u++; put(SP_G1, 1, 104, 214 - hop(u % 25, 25, 5)); if (u % 25 == 1) sfx(I_POP, 60);
        if (u > 50) { hide(SP_G1); wants_wine = true; return false; } return true;
    }
    x = strip_xy[s][0] - 13; y = strip_xy[s][1] - 13 + (s == 0 ? 14 : 0); u++;
    if (u < 0) { put(SP_G1, walk(u + 200), x + u * (x + 14) / 90, y); return true; }
    if (s == slip && u < 90) {                               /* polished it a bit too well */
        if (u < 30) put(SP_G1, (uint8_t)(4 + (u / 5) % 3), x + 12 + u / 2, y - 3 - hop(u, 30, 14)); else { put(SP_G1, 5, x + 27, y + 2); put(SP_SPARK + 5, 1, x + 30 + sn(u, 8), y - 3); }
        if (u == 1) sfx(I_BOING, 110);
        if (u == 30) sfx(I_CRUNCH, 100);
        if (u == 89) { slip = 99; u = 0; }
        return true;
    }
    put(SP_G1, u % 28 < 16 ? 9 : 10, x + (u > 28 ? 5 : 0), y);
    if (u == 16) sfx(I_CRUNCH, 60);
    if (u >= 16 && u < 42) put(SP_CLUMP, 0, x + 12 - (u - 16) * 2, y + 3 - hop(u - 16, 26, 20)); else hide(SP_CLUMP);
    if (u == 18) { V(23, 27, 0x20); w2(B_ART + A_STRIP + s); V(23, 27, 3); w2(strip_xy[s][0]); w2(strip_xy[s][1]); if (!s) refill = 0; }
    if (u >= 50) { u = 0; s++; hide(SP_CLUMP); }
    return true;
}
G(g_wine)                                                    /* a mug at the stall, and a wobbly way home */
{
    static bool path; int y = 193 - lift() / 2, x, w;
    if (!t) { path = wants_wine; wants_wine = false; }
    if (!path) t -= 80;                                      /* from the shovelled path, or from the left edge */
    if (t < 110) { put(SP_G1, walk(t + 800), path ? 104 + t * 7 / 110 : 111 - (110 - t) * 2 / 3, path ? 214 - t * (214 - y) / 110 : y + 8 - (t + 80) * 8 / 190); return true; }
    if (t < 170) { put(SP_G1, 1, 111, y - (t < 134 ? hop(t % 12, 12, 3) : 0)); if (t > 145) put(SP_CUP, (t >> 3) & 1, 122, 173 + (t - 145) / 3); if (t == 145) sfx(I_POP, 60); return true; }
    if (t < 400) {                                           /* three good gulps */
        int u = (t - 170) % 76, up = u > 24 && u < 56; put(SP_G1, 1, 111, y); put(SP_CUP, (t >> 3) & 1, up ? 118 : 121, y + (up ? 4 : 9)); if (u == 26) sfx(I_POP, 26); return true;
    }
    x = t - 400; w = sn(x / 3, 7); hide(SP_CUP);
    if (x % 60 == 30) sfx(I_POP, 80);                        /* hic! */
    put(SP_G1, x > 150 && x < 205 ? (uint8_t)(4 + (x / 9) % 3) : walk(x), 111 + (x < 150 ? x / 2 : x < 205 ? 75 : 75 + (x - 205) / 2), y + 8 + w + (x < 60 ? x / 5 : 12) - (x % 60 >= 30 && x % 60 < 42 ? hop(x % 60 - 30, 12, 7) : 0));
    if (x == 150) sfx(I_BOING, 90);
    if (x > 480) { hide(SP_G1); return false; } return true;
}
G(g_wizard)                                                  /* a visitor from the land of chaos */
{
    int y = 176 - lift();
    if (t == 0) sfx(I_WHOOSH, 90);
    if (t < 18) put(SP_PUFF, (uint8_t)(t / 6), 150, y); else if (t < 300) hide(SP_PUFF);
    if (t >= 10 && t < 306) put(SP_WIZ, t > 70 && t < 250 && (t / 20 & 1 || t < 110), 152, y);
    if (t == 72) { sfx(I_MAGIC, 120); party = 240; }
    if (t > 72 && t < 230 && t % 10 == 0) spark(168 + rn(50), 120 + rn(66));
    if (t == 300) sfx(I_POP, 100);
    if (t >= 300) { hide(SP_WIZ); put(SP_PUFF, (uint8_t)((t - 300) / 6), 150, y); }
    if (t >= 317) { hide(SP_PUFF); return false; } return true;
}
G(g_ufo)                                                     /* borrows a cow, brings her back */
{
    int x = t < 100 ? -30 + t * 5 / 4 : t < 520 ? 95 : 95 + (t - 520) * 3, y = 88 + sn(t / 3, 4), l = lift();
    if (t == 10 || t == 470) sfx(I_UFO, 70);
    put(SP_UFO, (t >> 3) & 1, x, y);
    if (t < 130) put(SP_COW, 0, t * 119 / 130 - 16, 192 - l - hop(t % 16, 16, 2));
    if (t >= 120 && t < 460) {
        int c = t < 230 ? (t - 130) * 9 / 10 : t < 350 ? 90 : 90 - (t - 350) * 9 / 10; if (c < 0) c = 0;
        if (t < 240 || t > 340) put(SP_BEAM, (t >> 2) & 1, 94, y + 10); else hide(SP_BEAM);
        if (c < 88) put(SP_COW, c > 4 && (t / 12 & 1), 103, 192 - l - c); else hide(SP_COW);
    } else hide(SP_BEAM);
    if (t == 240) sfx(I_BOING, 70);
    if (t > 640) { put(SP_COW, 0, 103 - (t - 640), 192 - l - hop(t % 16, 16, 3)); } else if (t >= 460) put(SP_COW, 0, 103, 192 - l);
    if (x > 330) hide(SP_UFO);
    if (t > 770) { hide(SP_COW); return false; } return true;
}
static uint8_t eyeset;
G(g_eyes)
{
    static const int16_t P[5][2] = {{150, 160}, {222, 163}, {104, 161}, {181, 158}, {28, 163}};
    uint8_t i; if (!t) eyeset = (uint8_t)rn(5);
    for (i = 0; i < 3; i++) { const int16_t *p = P[(eyeset + i) % 5]; put(SP_EYES + i, (t + i * 37) % 110 < 7, p[0], p[1] - lift()); }
    if (t > 420) { hideN(SP_EYES, 3); return false; } return true;
}
G(g_robin)
{
    int bx = 152, by = 189;
    if (t < 70) put(SP_ROBIN, (t >> 2 & 1) ? 2 : 0, bx + 140 - t * 2, by - 70 + t); else if (t < 420) put(SP_ROBIN, t % 60 < 24 && (t / 6 & 1), bx, by); else put(SP_ROBIN, (t >> 2 & 1) ? 2 : 0, bx - (t - 420) * 2, by - (t - 420));
    if (t == 90 || t == 210) sfx(I_MAGIC, 22);
    if (t > 505) { hide(SP_ROBIN); return false; } return true;
}
G(g_kid) { int x = 330 - t * 2, y = 176 + t * 2 / 5 - hop(t % 40, 40, 4); if (prog < 45) return false; if (!t) sfx(I_WHOOSH, 60); put(SP_KID, 0, x, y); if (x < -16) { hide(SP_KID); return false; } return true; }
G(g_gust) { if (!t) { gust = 260; sfx(I_WHOOSH, 110); } return t < 260; }
G(g_firework)
{
    uint8_t i;
    if (!t && !dry()) return false;
    for (i = 0; i < 3; i++) {
        static int16_t rx[3], ry[3]; int u = t - i * 25; if (u < 0) continue; u %= 90;
        if (u == 0) { rx[i] = 40 + rn(230); ry[i] = 22 + rn(40); }
        if (t - i * 25 - u > 520) { hide(SP_RK + i); hide(SP_BURST + i); continue; }
        if (u < 40) { put(SP_RK + i, 0, rx[i], 130 - (130 - ry[i]) * u / 40); hide(SP_BURST + i); }
        else if (u < 72) { static const uint8_t R[4] = {4, 9, 14, 18}; uint8_t f = (uint8_t)((u - 40) / 8); hide(SP_RK + i); if (u == 40) sfx(I_FIREWORK, 75); put(SP_BURST + i, f, rx[i] - R[f], ry[i] - R[f] + (u - 40) / 6); }
        else hide(SP_BURST + i);
    }
    return t < 700;
}
G(g_hoot) { if (!t) { sfx(I_HOOT, 90); owl_mood = 50; } return t < 60; }

#include "scenes2.h"
/* Christmas Eve: the sleigh lands on the roof, the presents go down the
 * chimney, the windows light up and the gnomes come out to unwrap. */
static void windows(uint8_t mode)
{
    uint8_t w, x, y;
    for (w = 0; w < 2; w++) for (y = 169; y < 173; y++) for (x = 0; x < 9; x++) if (x != 4)
        dot(mode ? LC[(mode + x / 5 + w) % 6] : (x + y) & 1 ? 11 : 15, (w ? 82 : 56) + x, y);
}
G(g_eve)
{
    int i, l = lift(), y = 192 - l / 2, u;
    if (t < 240) {                                           /* gliding down to the roof */
        int x = -112 + t * 154 / 240, k = 240 - t, h = 110 - k * k / 640 + sn(t / 5, 3) * k / 240 - l / 4;
        put(SP_SLEIGH, 1, x, h); for (i = 0; i < 2; i++) put(SP_DEER + 2 + i, (uint8_t)((t / 5 + i) & 3), x + 44 + i * 25, h + 1);
        if (t % 8 == 0) spark(x + rn(20), h + 26);
        if (t == 60) sfx(I_HOHO, 127);
        return true;
    }
    if (t < 620) {                                           /* down the chimney they go */
        u = t - 240; put(SP_SLEIGH, (u / 32) & 1, 42, 110 - l / 4); for (i = 0; i < 2; i++) put(SP_DEER + 2 + i, (uint8_t)((u / 40 + i) & 1), 86 + i * 25, 112 - l / 4 + (sn(u / 5 + i * 9, 2)));
        if (u == 1) sfx(I_CRUNCH, 110);
        if (u > 30 && u < 342) {
            int v = (u - 30) % 52, n = (u - 30) / 52;
            if (v < 30) put(SP_HOLD, (uint8_t)(n & 3), 60 + v * 24 / 30, 122 + v / 5 - hop(v, 30, 22)); else hide(SP_HOLD);
            if (v == 30) { sfx(I_POP, 110); spark(82 + rn(10), 124); spark(82 + rn(10), 120); }
            if (v == 44) { sfx(I_CRUNCH, 45); windows((uint8_t)(1 + n)); }
        }
        return true;
    }
    if (t < 900) {                                           /* and away */
        u = t - 620; if (!u) sfx(I_HOHO, 127); hide(SP_HOLD);
        put(SP_SLEIGH, 1, 42 + u + u * u / 300, 110 - l / 4 - u / 2); for (i = 0; i < 2; i++) put(SP_DEER + 2 + i, (uint8_t)((t / 4 + i) & 3), 86 + i * 25 + u + u * u / 300, 111 - l / 4 - u / 2 - 1);
        if (u % 7 == 0) spark(44 + u + u * u / 300, 134 - l / 4 - u / 2);
    } else { hide(SP_SLEIGH); hideN(SP_DEER + 2, 2); }
    if (t % 24 == 0 && t < 1500) windows((uint8_t)(1 + rn(6)));
    if (t < 700) return true;
    put(SP_DOOR, (t >> 4) & 1, 70, 169 - l / 4);
    if (t == 700) { sfx(I_MAGIC, 120); party = 240; next_song(); song = 1; }
    u = t - 720; if (u < 0) return true;
    if (u < 60) put(SP_G1, walk(u), 68 - u / 2, 178 - l / 2 + u / 4);
    if (u >= 40 && u < 100) put(SP_G2, walk(u), 70 + (u - 40) / 3, 178 - l / 2 + (u - 40) / 4);
    if (u < 60) put(SP_HOLD, 0, 69 - u / 2, 170 - l / 2 + u / 4);
    if (u >= 40 && u < 100) put(SP_HOLD2, 1, 71 + (u - 40) / 3, 170 - l / 2 + (u - 40) / 4);
    if (u >= 100 && u < 180) { put(SP_G1, 1, 38, y + 1 - hop(u % 20, 20, 4)); put(SP_G2, 1, 90, y + 1 - hop((u + 9) % 20, 20, 4)); put(SP_HOLD, 0, 51 + sn(u, 1), y + 10); put(SP_HOLD2, 1, 80 + sn(u + 9, 1), y + 10); }
    if (u >= 180) {
        int v = u - 180; if (!v) { sfx(I_FIREWORK, 90); sfx(I_MAGIC, 110); }
        if (v < 32) { static const uint8_t R[4] = {4, 9, 14, 18}; put(SP_BURST, (uint8_t)(v / 8), 55 - R[v / 8], y + 8 - R[v / 8]); put(SP_BURST + 2, (uint8_t)(v / 8), 85 - R[v / 8], y + 8 - R[v / 8]); } else if (v == 32) hideN(SP_BURST, 3);
        put(SP_HOLD, 6, 51, y + 8 - hop(v < 30 ? v : 0, 30, 24)); put(SP_HOLD2, 7, 77, y + 7 - hop(v < 30 ? v : 0, 30, 26));
        put(SP_G1, 1, 38, y + 1 - hop(v % 24, 24, 9)); put(SP_G2, 1, 90, y + 1 - hop((v + 12) % 24, 24, 9));
        if (v % 48 == 5) sfx(I_POP, 40);
    }
    if (u >= 80 && u < 150) xp(V0, vw(u), 69 - (u - 80) / 12, 184 - l / 2 + (u - 80) * 22 / 70); else if (u >= 150) { int v = u - 180; xp(V0, v < 0 ? XF_VAL : (uint8_t)(XF_VAL + (v / 40 & 1 ? 3 : 4)), 63, 206 - l / 2 - (v > 0 ? hop(v % 30, 30, 7) : 0)); if (v > 20) hearts(VH, 4, v, 62, 182 - l / 2); }
    if (u >= 200) for (i = 0; i < 16; i++) {                 /* the greeting tumbles in letter by letter */
        if (u > 330 && u < 835 && ((u >> 1) + i) & 1) continue;   /* bobbing: half of them at a time */
        int v = u - 200 - i * 6, tx = i < 5 ? 120 + i * 16 : 72 + (i - 5) * 16, ty = (i < 5 ? 58 : 86) + sn(u / 3 + i * 5, 4);   /* two lines: half the load */
        if (v < 0) hide(SP_LET + i); else if (v < 30) put(SP_LET + i, 0, tx, ty - (30 - v) * 3); else { v = u - 840 - i * 5; put(SP_LET + i, 0, tx, v > 0 ? ty - v * 3 : ty); }   /* they leave one by one: together they would overfill the lines of the clouds */
    }
    if (u >= 860 && u < 960) { int v = u - 860; hide(SP_HOLD); hide(SP_HOLD2); hideN(VH, 5); y = y + 1 - v * (y - 177 + l / 2) / 100; put(SP_G1, walk(v), 38 + v * 32 / 100, y); put(SP_G2, walk(v), 90 - v * 20 / 100, y); xp(V0, vw(v), 63 + v * 6 / 100, 206 - l / 2 - v * 22 / 100); if (v == 99) sfx(I_POP, 60); }
    if (u < 960) return true;
    hide(SP_DOOR); hide(SP_G1); hide(SP_G2); hide(SP_HOLD); hide(SP_HOLD2); hideN(V0, 5); hideN(SP_LET, 16); windows(0);
    return false;
}
/* what a gimmick occupies; two with a common bit never run together */
enum { R_G1 = 1, R_G2 = 2, R_SKY = 4, R_ICE = 8, R_LANE = 16, R_YARD = 32, R_HOLD = 64, R_FENCE = 128, R_MID2 = 256, R_CUP = 512, R_XS = 1024, R_XY = 2048, R_XF = 4096, R_V = 8192, R_VIA = 16384 };
#define R_LX (R_LANE | R_XF)
static const struct { bool (*fn)(int); uint8_t key; uint16_t res, rest; } GM[] = {
    {g_santa, ' ', R_SKY, 3600}, {g_moon, 'm', R_SKY, 2600}, {g_star, 's', 0, 900}, {g_train, 't', R_VIA, 1300}, {g_yeti, 'y', R_MID2, 2400},
    {g_doe, 'r', R_MID2, 1900}, {g_fox, 'f', R_LANE, 1700}, {g_hare, 'h', R_LANE | R_G2, 1500}, {g_peek, 'p', 0, 800}, {g_squirrel, 'e', R_FENCE, 1500},
    {g_penguin, 'i', R_ICE, 1200}, {g_sled, 'l', R_G1 | R_LANE, 2200}, {g_fight, 'b', R_G1 | R_G2 | R_YARD, 2000}, {g_slip, 'a', R_G1 | R_ICE, 2300},
    {g_roof, 'd', R_G1 | R_YARD | R_HOLD, 2300}, {g_thief, 'g', R_G1 | R_G2 | R_HOLD | R_LANE, 2500}, {g_shovel, 'c', R_G1 | R_YARD, 1500}, {g_wine, 'q', R_G1 | R_YARD, 1800},
    {g_wizard, 'z', R_YARD, 3500}, {g_ufo, 'u', R_SKY | R_YARD | R_FENCE, 5200}, {g_eyes, 'x', 0, 1000}, {g_robin, 'v', 0, 1700}, {g_kid, 'k', R_YARD, 1900},
    {g_gust, 'w', 0, 2100}, {g_firework, 'o', 0, 6000}, {g_hoot, 'j', 0, 1100},
    {g_vhello, 0, R_V | R_LANE, 3200}, {g_vskate, 0, R_V | R_ICE, 3000}, {g_vdeer, 0, R_V | R_MID2 | R_YARD, 3400}, {g_vangel, 0, R_V | R_LANE, 3600},
    {g_vdance, 0, R_V | R_XY | R_YARD, 3400}, {g_vsled, 0, R_V | R_YARD | R_LANE, 2800}, {g_vride, 0, R_V | R_SKY, 5000},
    {g_ducks, 0, R_ICE | R_XY, 1200}, {g_frog, 0, R_LX, 1500}, {g_nessie, 0, R_ICE | R_XY, 5000}, {g_hedgehog, 0, R_LX, 2600}, {g_mouse, 0, R_LX, 3000}, {g_ginger, 0, R_LX, 3200},
    {g_nutcracker, 0, R_LX, 3300}, {g_sheep, 0, R_LX | R_YARD, 3500}, {g_mole, 0, R_LX, 2600}, {g_snowroll, 0, R_LX, 2700}, {g_jack, 0, R_LX, 3300},
    {g_choir, 0, R_XY | R_YARD, 2800}, {g_tower, 0, R_XY | R_YARD, 3000}, {g_fishing, 0, R_XY | R_ICE, 2800}, {g_rocketgnome, 0, R_XY | R_YARD, 4500}, {g_yetiwine, 0, R_XY | R_YARD | R_MID2, 4200},
    {g_snowdance, 0, R_XY | R_YARD | R_CUP, 5000}, {g_kings, 0, R_VIA | R_XS, 8000}, {g_handcar, 0, R_VIA, 3000}, {g_aurora, 0, R_XS, 9000}, {g_balloon, 0, R_XS, 5000},
    {g_dragon, 0, R_XS, 9000}, {g_geese, 0, R_XS, 3000}, {g_witch, 0, R_XS, 5000}, {g_plane, 0, R_XS, 2200}, {g_micechoir, 0, R_XY, 2600},
    {g_eve, '1', 4 | 1 | 2 | 32 | 64 | 16 | 512 | 8192, 30000}};   /* keep last */
#define G_FIREWORK 24
#define GN (sizeof GM / sizeof GM[0])
static const uint8_t EVE_AT[3] = {8, 45, 85};    /* percent of snow at which the presents come */
static uint8_t eve, eve_due; static int parade = -1; static uint8_t goto_prog;
static uint8_t gr[GN], gm[GN]; static int gt[GN]; static int cool[GN];
static uint16_t busy; static uint8_t running;
/* Pictures that a scene owns alone can be turned round on the VDP, so the scene may run either way. */
static const uint16_t TURN[][2] = {{A_FOX, 5}, {A_FOXL, 3}, {A_HARE, 3}, {A_MOUSE, 2}, {A_CATRUN, 4}, {A_NUT, 3}, {A_HEDGE, 2}, {A_WITCH, 1}, {A_PLANE, 2}, {A_DRAGON, 2}, {A_FLAME, 2}, {A_MINI, 2}, {A_GOOSE, 2}, {A_FROG, 2}};
static uint8_t turned[sizeof TURN / sizeof TURN[0]];
static const struct { bool (*fn)(int); uint8_t a, b; } TS[] = {{g_fox, 0, 0}, {g_ginger, 0, 1}, {g_hare, 2, 2}, {g_mouse, 3, 4}, {g_nutcracker, 5, 5}, {g_hedgehog, 6, 6}, {g_witch, 7, 7}, {g_plane, 8, 8}, {g_dragon, 9, 10}, {g_moon, 11, 11}, {g_geese, 12, 12}, {g_frog, 13, 13}, {g_balloon, 99, 99}, {g_vhello, 99, 99}, {g_mole, 99, 99}};
static void turn(uint8_t k, uint8_t want)
{
    uint16_t a;
    if (k > 90 || turned[k] == want) return;
    turned[k] = want;
    for (a = TURN[k][0]; a < TURN[k][0] + TURN[k][1]; a++) { V(23, 0, 0xA0); w2(B_ART + a); V(24, 4); w2(art_dim[a][0]); }
}
static void start(uint8_t i)
{
    uint8_t k;
    if (gt[i] < 0 && !(busy & GM[i].res)) {
        gr[i] = (uint8_t)(rnd() >> 5); gm[i] = 0;
        for (k = 0; k < sizeof TS / sizeof TS[0]; k++) if (TS[k].fn == GM[i].fn) { gm[i] = (rnd() >> 6) & 1; turn(TS[k].a, gm[i]); turn(TS[k].b, gm[i]); }
        gt[i] = 0; busy |= GM[i].res; running++;
    }
}
static void director(int dt)
{
    static int pause = 90; uint8_t i, n;
    static int rest_;
    if ((rest_ += dt) > 7) { for (i = 0; i < GN; i++) if (cool[i] > 0) cool[i] -= rest_; rest_ = 0; }
    if (wants_wine) for (i = 0; i < GN; i++) if (GM[i].fn == g_wine) start(i);
    pause -= dt;
    cool[GN - 1] = 30000;                                     /* never by chance: once per snowfall, on cue */
    if (eve < 3 && prog >= EVE_AT[eve]) { eve_due = 1; eve++; }
    if (eve_due) { start(GN - 1); if (gt[GN - 1] >= 0) eve_due = 0; else pause = 60; }
    if (parade >= 0) {                                       /* test mode: one scene after the other */
        if (!running) {
            static char ln[24]; uint8_t f = weigh ? mos_fopen("/xmas/load.txt", FA_WRITE | FA_OPEN_APPEND) : 0;
            if (f && weigh) mos_fwrite(f, ln, sprintf(ln, "%d %d\n", parade, worst));
            if (f) mos_fclose(f);
            worst = -999;
            if (++parade >= (int)GN) parade = 0; start((uint8_t)parade); }
        pause = 999;
    }
    if (pause <= 0 && running < (quick ? 5 : 4)) {
        i = (uint8_t)rn(GN);
        for (n = 0; n < GN; n++, i = (uint8_t)((i + 1) % GN)) if (gt[i] < 0 && cool[i] <= 0 && !(busy & GM[i].res)) { start(i); break; }
        pause = quick ? 50 + rn(100) : 200 + rn(700);
    }
    for (i = 0; i < GN; i++) if (gt[i] >= 0) {
        bool go = true; int k = dt;                          /* step every frame so no event time is skipped */
        RX = gr[i]; MIR = gm[i]; while (k-- && go) go = GM[i].fn(gt[i]++); MIR = false;
        if (!go) { cool[i] = (quick ? 1 : 3) * (int)(GM[i].rest + rn(GM[i].rest / 2)); if (gt[i] < 3) cool[i] = 400; gt[i] = -1; busy &= (uint16_t)~GM[i].res; running--; }
    }
}

/* How much of the VDP's time do the scanlines eat? Times a fixed drawing job
 * while more and more sprites share the lines; stops well before the limit. */
static uint16_t job(void)
{
    uint32_t a; uint16_t i; uint8_t n; static uint8_t c;
    flush(); waitvblank(); a = getsysvar_time();
    for (n = 0; n < 6; n++) { for (i = 0; i < 400; i++) dot((uint8_t)(1 + (i & 3)), i % 320, 100 + n); c = c == 3 ? 5 : 3; V(31, c, 0, 23, 0, 0x82); flush(); i = 600; while (i-- && getsysvar_cursorX() != c) waitvblank(); }
    return (uint16_t)((getsysvar_time() - a) / 2);
}
static uint16_t bench_t[2][9];
static void bench(void)
{
    static const uint8_t P[30] = {0,1,2,3,4,5,6,SP_XB,SP_XB+1,SP_XB+2,SP_XY,SP_XY+1,SP_XY+2,SP_XY+3,SP_XY+4,SP_XY+5,SP_XY+6,SP_XF,SP_XF+1,SP_XF+2,SP_XF+3,SP_XF+4,SP_XF+5,SP_XF+6,SP_XV,SP_XV+1,SP_XV+2,SP_XV+3,SP_XV+4,SP_XV+5};
    uint8_t m, k, j; uint16_t base = 0;
    for (m = 0; m < 2; m++) {
        for (j = 0; j < 30; j++) hide(P[j]);
        if (m) put(SP_N - 1, 0, 0, 230); else hide(SP_N - 1);
        for (k = 0; k < 7; k++) {                            /* k columns of 56 pixels, four rows */
            for (j = 0; j < k * 4; j++) xp(P[j], XF_AURORA, (j / 4) * 44, 58 + (j & 3) * 58);
            for (j = 0; j < 110; j++) { sprites_out(); flush(); if (j > 104) waitvblank(); }
            bench_t[m][k] = job(); if (!base) base = bench_t[0][0];
            if (bench_t[m][k] > base * 5 / 2) break;
        }
    }
}
/* -m: what does each VDP command cost? 200 of a kind, timed until the VDP answers. */
static uint16_t cost_[2][7];
__attribute__((noinline)) static void costs(void)
{
    uint8_t m, k, n, c = 3; uint16_t t; uint32_t g;
    prof_on = 0;
    for (m = 0; m < 2; m++) {
        if (m) { for (k = 0; k < 40; k++) put(SP_FL + k, 0, k * 8, k * 6); for (k = 0; k < 4; k++) put(SP_CLF + k, 0, k * 70, k * 30); }
        sprites_out(); V(23, 27, 7, SP_N); flush(); waitvblank(); waitvblank();
        for (k = 0; k < 7; k++) {
            uint8_t rep; g = 0;
            for (rep = 0; rep < 4; rep++) {
                waitvblank(); t = ticks();
                for (n = 0; n < 50; n++) switch (k) {
                    case 0: V(17, 15); break;                                         /* nearly nothing, 2 bytes */
                    case 1: V(18, 0, 15, 25, 69); w2(n); w2(3); break;                 /* colour and dot, 9 */
                    case 2: V(25, 69); w2(n); w2(3); break;                            /* dot, 6 */
                    case 3: V(23, 27, 4, SP_FL + n % 40, 23, 27, 13); w2(n * 6); w2(n * 4); break;   /* sprite move, 11 */
                    case 4: V(23, 0, 0xA0); w2(B_OCC + 1); V(5, 2); w2(5); b1(0); break;             /* buffer adjust, 10 */
                    case 5: note((uint8_t)(1 + n % 10), 1, 440, 20); break;            /* note */
                    default: V(23, 27, 4, SP_FL + n % 40, 23, 27, 10, 0); break;       /* sprite frame, 8 */
                }
                c = c == 3 ? 5 : 3; V(31, c, 0, 23, 0, 0x82); if (m) send_picture(); else flush();
                while (getsysvar_cursorX() != c && (uint16_t)(ticks() - t) < 60000) {}
                g += (uint16_t)(ticks() - t);
            }
            cost_[m][k] = (uint16_t)(g * 125 / 9 / 200);                               /* microseconds each */
        }
    }
}
/* A firmware image is larger than the RAM that hexload can fill, so it arrives in
 * pieces: put vdp.1 .. vdp.4 together and print length and CRC32 of what the card holds. */
static int join(void)
{
    static const char *OUT = "/xmas/vdpfast.bin"; static uint8_t buf[4096]; static uint32_t tab[256];
    char n[] = "/xmas/vdp.1"; uint8_t o, f, k, j; uint16_t i, got; uint32_t crc = 0xFFFFFFFFUL, len = 0;
    if (!(o = mos_fopen(OUT, FA_WRITE | FA_CREATE_ALWAYS))) return 4;
    for (k = 1; k <= 4; k++) {
        n[10] = (char)('0' + k);
        if (!(f = mos_fopen(n, FA_READ))) { printf("%s fehlt\r\n", n); mos_fclose(o); return 4; }
        while ((got = (uint16_t)mos_fread(f, (char *)buf, sizeof buf))) if (mos_fwrite(o, (char *)buf, got) != got) { printf("Schreibfehler\r\n"); return 4; }
        mos_fclose(f);
    }
    mos_fclose(o);
    for (i = 0; i < 256; i++) { uint32_t c = i; for (j = 0; j < 8; j++) c = c & 1 ? 0xEDB88320UL ^ (c >> 1) : c >> 1; tab[i] = c; }
    if (!(f = mos_fopen(OUT, FA_READ))) return 4;
    while ((got = (uint16_t)mos_fread(f, (char *)buf, sizeof buf))) { len += got; for (i = 0; i < got; i++) crc = tab[(uint8_t)(crc ^ buf[i])] ^ (crc >> 8); }
    mos_fclose(f); printf("Firmware: %lu Byte, CRC32 %08lx\r\n", (unsigned long)len, (unsigned long)~crc);
    return 0;
}
__attribute__((noinline)) static void prof_report(uint16_t frames)
{
    if (prof_on && frames) {
        static const char *N[PROFS] = {"warten", "Musik/Tasten", "Wolken", "Schnee", "Flocken", "Regie", "Umgebung", "Lichter", "Rest", "Sprites", "-", "senden"}; uint8_t k;
        for (k = 0; k < PROFS; k++) printf("\r\n%s %lu, laengstes Bild %u", N[k], (unsigned long)(prof_[k] / frames), prof_max[k]);
        printf("\r\nje Bild: %lu Byte, davon Leitung %lu (1200 = 1 Bild), zu lang: %u\r\n", (unsigned long)(prof_out / frames), (unsigned long)(prof_wait / frames), prof_over);
    }
}
int main(int argc, char **argv)
{
    struct keyboard_event_t e; uint8_t i, remote = 0; int slow = 0; uint32_t last, now, t0; uint16_t hold = 0; uint16_t frames = 0; uint32_t snowed = 0, heard, asked = 0; bool measure = false; uint8_t ticket = 0, usb = 0, cost = 0; uint16_t late = 0;
    for (i = 1; i < argc; i++) { if (!strcmp(argv[i], "-u")) remote = 1; if (!strcmp(argv[i], "-b")) measure = true;
        if (!strcmp(argv[i], "-j")) return join();
        if (!strcmp(argv[i], "-l")) weigh = 1;
        if (!strcmp(argv[i], "-m")) cost = 1;
        if (!strcmp(argv[i], "-w")) wtime = 60;                /* clouds at once, at the normal pace */
        if (!strcmp(argv[i], "-t")) { IO(TMR1_CTL) = 0; IO(TMR1_RR_L) = 0; IO(TMR1_RR_H) = 0; IO(TMR1_CTL) = 0x1F; prof_on = 1; }
        if (!strcmp(argv[i], "-x")) {                        /* back to the other firmware the VDP keeps */
            V(23, 0, 0xA1, 0, 'u', 'n', 'l', 'o', 'c', 'k'); V(23, 0, 0xA1, 2); flush();
            IO(TMR1_CTL) = 0; IO(TMR1_RR_L) = 0; IO(TMR1_RR_H) = 0; IO(TMR1_CTL) = 0x1F;   /* no picture, no vblank while it restarts */
            for (i = 0; i < 100; i++) { uint16_t t = ticks(); while ((uint16_t)(ticks() - t) < 3600) {} }
            V(23, 0, 0x80, 1); flush(); { uint16_t t = ticks(); while ((uint16_t)(ticks() - t) < 36000) {} }
            vdp_mode(0); V(23, 0, 0xFE, 1); flush(); return 0;
        } if (argv[i][0] == '-' && argv[i][1] == 's') { parade = atoi(argv[i] + 2) - 1; if (parade < 0) parade = GN; eve = 3; } if (argv[i][0] == '-' && argv[i][1] == 'p') goto_prog = (uint8_t)atoi(argv[i] + 2); if (!strcmp(argv[i], "-f")) { quick = 1; snow_frames = 7000; wtime = 60; } }
    vdp_mode(8);
    V(23, 0, 0xFE, 0, 23, 1, 0, 23, 0, 0xC0, 0); flush();    /* console mirror off: it slows the link tenfold */
    if (!load()) { V(23, 0, 0xFE, 1); flush(); vdp_mode(0); mos_puts("xmas: Dateien fehlen (/xmas)\r\n", 0, 0); return 1; }
    kbuf_init(16);
    {   /* no two evenings alike: the seed lives on the card */
        uint8_t f = mos_fopen("/xmas/seed.dat", FA_READ); uint16_t v = 0;
        if (f) { mos_fread(f, (char *)&v, 2); mos_fclose(f); }
        seed ^= v * 31 + (uint16_t)getsysvar_time(); if (!seed) seed = 1;
        for (i = 0; i < 9; i++) v = rnd();
        if ((f = mos_fopen("/xmas/seed.dat", FA_WRITE | FA_CREATE_ALWAYS))) { mos_fwrite(f, (char *)&v, 2); mos_fclose(f); }
    }
    for (i = 0; i < GN; i++) { gt[i] = -1; cool[i] = rn(GM[i].rest / 2); }
    cool[0] = 500; cool[2] = 0; cool[3] = 200;
    dissolve(); flakes_init();
    while (prog < goto_prog) { for (i = 0; i < 100; i++) snow_run(); prog = (uint8_t)(runs_ / (SNOW_RUNS / 100 + 1)); flush(); }
    snow_f = runs_ / 64 * snow_frames / (SNOW_RUNS / 64) ;
    t0 = last = heard = getsysvar_time();
    memset(prof_, 0, sizeof prof_); prof_out = prof_wait = 0; if (prof_on) prof_t = ticks();
    if (cost) costs();
    else if (measure) bench();
    else for (;;) {
        int dt; bool quit = false;
        prof(11);
        waitvblank(); now = getsysvar_time(); prof(0);
        music((int)((now - heard) / 2)); heard += (now - heard) / 2 * 2;    /* the band never waits for the picture */
        if (usb > 1) {                                       /* console window open: nothing but music for three frames */
            if (++usb < 5) { flush(); continue; }
            V(23, 0, 0xFE, 0); usb = 0;
        } else if (ticket && getsysvar_cursorX() == (ticket == 3 ? 5 : ticket == 5 ? 7 : 3) && now - asked < 60) { late++; flush(); continue; }   /* VDP two pictures behind: skip this one */
        else if (usb == 1) { V(23, 0, 0xFE, 1); flush(); usb = 2; continue; }
        dt = (int)((now - last) / 2); last += dt * 2;
        if (dt < 1) dt = 1;
        if (dt > 1) slow++;
        if (dt > 6) { dt = 6; last = now; }
        T += (uint16_t)dt; frames++;
        while (kbuf_poll_event(&e)) {
            uint8_t k = e.ascii; if (!e.isdown && e.vkey) continue;
            if (k >= 'A' && k <= 'Z') k += 32;
            if (k == 27 || e.vkey == 0x7D) quit = true;
            if (k == 'n') next_song();
            if (k == '+') snow_frames = snow_frames > 7000 ? snow_frames / 2 : 138000UL;
            if (k == '0') hold = 9001;
            if (k == '#' || k == '5') { if (weather == GATHER || weather == SNOWING) { weather = PARTING; wtime = 900; } else { weather = CLEAR; wtime = 0; } }   /* snow on, snow off */
            for (i = 0; i < GN; i++) if (GM[i].key && GM[i].key == k) { if (i == GN - 1) eve_due = 1; else start(i); }
        }
        if (quit) break;
        prof(1); clouds(dt); prof(2); snowed += amount * dt; if (snowed >> 8) { snowfall((int)(snowed >> 8)); snowed &= 255; } prof(3); flakes(T, dt); prof(4); director(dt); prof(5); drops(); sparks(); ambient(); prof(6); lights(); prof(7);
        if (party) party--;
        if (runs_ >= SNOW_RUNS - 2 || step_ >= 72) hold += (uint16_t)dt;   /* enjoy the buried village, then start over */
        if (hold && hold < 5) { start(G_FIREWORK); cool[0] = 0; }
        if (hold > 9000 && running == 0) { hold = 0; eve = 0; gifts = 0; refill = REFILL; hideN(SP_GIFT, 6); dissolve(); last = heard = getsysvar_time(); }
        else if (hold > 9000) for (i = 0; i < GN; i++) cool[i] = 600;
        prof(8); sprites_out(); prof(9);
        if (remote && (frames & 127) == 0) usb = 1;          /* let keys from the USB console in, soon */
        ticket = ticket == 3 ? 5 : ticket == 5 ? 7 : 3; V(31, ticket, 0, 23, 0, 0x82); asked = now;   /* the VDP answers once it has drawn all this */
        send_picture();
    }
    now = getsysvar_time() - t0;
    kbuf_deinit();
    for (i = 0; i < 14; i++) V(23, 0, 0x85, i, 10);
    V(23, 27, 17); flush(); vdp_mode(0); V(23, 1, 1, 23, 0, 0xFE, 1); flush();
    if (cost) for (i = 0; i < 14; i++) printf("%sKosten %u: %u us\r\n", i % 7 ? "" : "\r\n", i, cost_[i / 7][i % 7]);
    if (measure) { uint8_t m, k; for (m = 0; m < 2; m++) { printf("Last %u:", m); for (k = 0; k < 7; k++) printf(" %u", bench_t[m][k]); printf("\r\n"); } }
    prof_report(frames);
    printf("Frohe Weihnachten! Bilder %u, Vblanks %u, verspaetet %d, VDP beschaeftigt %u, Schnee %u%%, Firmware %s (%u)\r\n", frames, (unsigned)(now / 2), slow, late, prog, fast ? "schnell" : "original", probe_);
    return 0;
}

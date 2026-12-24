/* The long show: Valentina and the second cast. Included by main.c.
 * XV/XY/XF/XB/XS are pools of sprites that can each show every frame of the
 * XF_ list; the last argument of xp() is the line the feet stand on. */
static void xput(uint8_t id, uint8_t f, int x, int y) { put(id, f, MIR ? 320 - x - art_dim[xfr[f]][0] : x, y); }
static void xp(uint8_t id, uint8_t f, int x, int foot) { xput(id, f, x, foot - art_dim[xfr[f]][1]); }
static uint8_t vw(int t) { uint8_t k = (uint8_t)((t / 9) & 3); return (uint8_t)(XF_VAL + (k == 1 ? 1 : k == 3 ? 2 : 0)); }
static uint8_t gw(int t) { return (uint8_t)(XF_GNOME + walk(t)); }
static uint8_t gw2(int t) { return (uint8_t)(XF_GNOME2 + walk(t)); }
static void hearts(uint8_t id, uint8_t n, int t, int x, int y)     /* hearts bubbling up from x,y */
{
    uint8_t i;
    for (i = 0; i < n; i++) { int a = (t + i * 60 / n) % 60; xput(id + i, (uint8_t)(XF_HEART + (a > 38)), x + sn(a + i * 21, 6) + i * 3, y - a / 2); }
}
#define V0 SP_XV
#define VH (SP_XV + 1)                       /* V0's five helpers */

/* --- Valentina --------------------------------------------------------- */
G(g_vhello)                                                  /* comes for a walk, waves to whoever is watching */
{
    int stop = 50 + RX % 180, y = 233 - lift() / 2, w = stop * 2 + 28, i = t - w;
    if (i < 0) { xp(V0, vw(t), t / 2 - 14, y); return true; }
    if (i < 300) { xp(V0, (uint8_t)(i > 220 ? XF_VAL + 4 : i % 40 < 20 ? XF_VAL + 3 : XF_VAL), stop, y - (i > 220 ? hop(i % 26, 26, 7) : 0)); if (i > 60) hearts(VH, 3, i, stop + 3, y - 24); return true; }
    hideN(VH, 3); i -= 300; xp(V0, vw(i), (RX & 1) ? stop + i / 2 : stop - i / 2, y);
    if (i > 580) { hide(V0); return false; } return true;
}
G(g_vskate)                                                  /* loops and a pirouette on the ice */
{
    int a, u; uint8_t f;
    if (prog < 48) return false;
    t -= 130; if (t < 0 || t > 1536) { int q = t < 0 ? -t : t - 1536; xp(V0, vw(q), 266 + q / 2, 216); hideN(VH, 3); if (t > 1660) { hide(V0); return false; } return true; }
    a = t / 6; u = t % 500;
    f = sn(a, 9) < -2 ? XF_VAL + 5 : (u / 12) & 1 ? XF_VAL + 1 : XF_VAL + 2;
    if (u > 300 && u < 390) { static const uint8_t R[4] = {0, 3, 5, 4}; f = (uint8_t)(XF_VAL + R[(u / 4) & 3]); if (u == 301) sfx(I_MAGIC, 60); hearts(VH, 3, u, 236 + sn(a + 16, 30), 186 + sn(a, 6)); } else hideN(VH, 3);
    xp(V0, f, 236 + sn(a + 16, 30), 216 + sn(a, 6));
    if (t % 5 == 0) dot(15, 242 + sn(a + 16, 30), 216 + sn(a, 6));
    return true;
}
G(g_vdeer)                                                   /* the doe lets herself be stroked */
{
    int l = lift(), y = 196 - l / 2, dx = t < 260 ? 322 - t * 158 / 260 : t < 760 ? 164 - 0 : 164 + (t - 760) / 3;
    xp(VH, t < 760 ? XF_DOEL : XF_DOEL, dx, y - (t > 420 && t < 430)); 
    if (t < 280) xp(V0, vw(t), t * 169 / 280 - 14, y + 6); else if (t < 760) xp(V0, (uint8_t)(t % 50 < 25 ? XF_VAL + 3 : XF_VAL), 155, y + 4);
    else xp(V0, vw(t), 155 - (t - 760) / 2, y + 4 + (t - 760) / 14);
    if (t > 300 && t < 740) hearts(VH + 1, 3, t, 160, y - 22); else hideN(VH + 1, 3);
    if (t > 1240) { hideN(V0, 5); return false; } return true;
}
G(g_vangel)                                                  /* a snow angel, and it stays for a while */
{
    int y = 233 - lift() / 3;
    if (prog < 52) return false;
    if (t < 150) xp(V0, vw(t), t / 2 - 14, y);
    else if (t < 170) xp(V0, XF_VAL + 4, 61, y - hop(t - 150, 20, 10));
    else if (t < 420) { xp(V0, (uint8_t)(XF_VAL + 6 + ((t / 18) & 1)), 56, y); if (t == 170) sfx(I_CRUNCH, 80); if (t > 200) xp(VH, XF_ANGEL, 56, y); }
    else if (t < 520) { xp(V0, XF_VAL + 4, 84, y - hop(t % 25, 25, 8)); if (t % 25 == 0) sfx(I_POP, 40); hearts(VH + 1, 2, t, 88, y - 22); }
    else if (t < 720) { hideN(VH + 1, 2); xp(V0, vw(t), 84 - (t - 520) / 2, y); }
    else hide(V0);
    if (t > 1300) xp(VH, (uint8_t)(XF_ANGEL + (t > 1360 ? 2 : 1)), 56, y);
    if (t > 1420) { hide(VH); return false; } return true;
}
G(g_vdance)                                                  /* ring dance in front of the tree */
{
    uint8_t i; int l = lift() / 2, u = t < 300 ? t : t; 
    if (t == 0) sfx(I_JING, 90);
    if (t < 300 || t >= 1600) {                              /* walk on in single file, and off again */
        int q = t < 300 ? (t - 300) * 3 / 4 : (t - 1600) * 3 / 4;
        for (i = 0; i < 4; i++) { int a = (t < 300 ? 0 : 1300 / 5) + i * 16; xp(i ? (uint8_t)(SP_XY + i) : V0, i == 0 ? vw(t) : i == 2 ? gw2(t) : gw(t), 168 + sn(a + 16, 32) + q, 201 - l + sn(a, 7)); }
        hideN(VH, 3); if (q > 200) { hide(V0); hideN(SP_XY, 4); return false; } return true;
    }
    u -= 300;
    for (i = 0; i < 4; i++) {
        int a = u / 5 + i * 16, x = 168 + sn(a + 16, 32), y = 201 - l + sn(a, 7) - hop((t + i * 7) % 20, 20, 5);
        xp(i ? (uint8_t)(SP_XY + i) : V0, i == 0 ? (sn(a, 9) < -3 ? XF_VAL + 5 : XF_VAL + 4) : i == 2 ? gw2(t) : gw(t), x, y);
    }
    if (t % 80 == 0) sfx(I_JING, 60);
    if (t % 160 < 100) hearts(VH, 3, t, 170, 172 - l); else hideN(VH, 3);
    return true;
}
G(g_vsled)                                                   /* toboggan with a gnome hanging on */
{
    int x = 330 - t * 7 / 4, y = 208 + t / 9 - hop(t % 44, 44, 6);
    if (prog < 45) return false;
    if (t == 0) sfx(I_WHOOSH, 90);
    if (t % 44 == 43) sfx(I_CRUNCH, 45);
    if (t < 210) xp(V0, XF_VSLED, x, y); else hide(V0);
    if (t > 40 && t < 215 && t % 6 == 0) spark(x + 26, y - 3);
    if (t < 260) return true;                                /* ... and up again on foot, that is the deal */
    { int u = t - 260; xp(V0, vw(u), u / 2 - 14, 230); xp(VH, gw(u), u / 2 - 34, 231); put(VH + 1, (uint8_t)(XF_GIFT), u / 2 - 33, 207 + (u / 9 & 1));
      if (u > 700) { hideN(V0, 3); return false; } }
    return true;
}
G(g_vride)                                                   /* Santa takes her for a spin */
{
    int x = 330 - 0, y, i; x = t - 60; y = 56 + RX % 24 + sn(t / 8, 12);
    if (!t) sfx(I_HOHO, 110);
    put(V0, XF_VAL + 8, x + 13, y - 6 + (t / 12 & 1)); put(SP_SLEIGH, (t / 60) & 1, x, y);
    for (i = 0; i < 3; i++) put(SP_DEER + 1 + i, (uint8_t)((t / 6 + i) & 3), x + 44 + i * 25, y + 1 + sn(t / 8 + i * 2 + 2, 3));
    hearts(VH, 3, t, x + 8, y - 8);
    if (t % 8 == 0) spark(x + rn(16), y + 26);
    if (x > 330) { hideN(V0, 4); hide(SP_SLEIGH); hideN(SP_DEER, 4); return false; } return true;
}

/* --- the pond before it freezes ---------------------------------------- */
G(g_ducks)
{
    uint8_t i; if (prog > 26 && !t) return false;
    for (i = 0; i < 4; i++) {
        int q = t - 96 - i * 26, a = (q < 0 ? 0 : q > 1728 ? 1728 : q) / 9, x = 238 + sn(a + 16, 30) + (q < 0 ? -q / 3 : q > 1728 ? (q - 1728) / 3 : 0), y = 216 + sn(a, 6); bool left = q < 0 || (q <= 1728 && sn(a + 1, 100) > 0);
        if (!i) xp(SP_XY, (uint8_t)(XF_DUCK + left * 2 + ((t % 160) < 20)), x, y); else xp(SP_XY + i, (uint8_t)(XF_CHICK + left), x + 2, y + ((t / 9 + i) & 1));
    }
    if (t > 2080) { hideN(SP_XY, 4); return false; } return true;
}
G(g_frog)
{
    int u = t % 64, n = t / 64, x = n * 15 - 24 + (u < 24 ? u * 15 / 24 : 15); if (prog > 30 && !t) return false;
    xp(SP_XF, (uint8_t)(XF_FROG + (u < 24)), x, 232 - (u < 24 ? hop(u, 24, 11) : 0)); if (u == 23) sfx(I_POP, 24);
    if (n > 22) { hide(SP_XF); return false; } return true;
}
G(g_nessie)                                                  /* something lives down there */
{
    uint8_t f; if (prog > 28 && !t) return false;
    f = t < 90 ? 0 : t < 130 ? 1 : t < 560 ? 2 : t < 600 ? 1 : 0;
    xp(SP_XY, (uint8_t)(XF_NESSIE + f), 236 + sn(t / 10, 5), 217); xp(SP_XY + 1, XF_HUMP, 226 + sn(t / 10, 5), 217); xp(SP_XY + 2, XF_HUMP, 216 + sn(t / 10, 5), 218);
    xp(SP_XY + 3, XF_FX, 237 + sn(t / 10, 5), 218 + (t >> 4 & 1));
    if (t == 130) sfx(I_HOOT, 60);
    if (t > 680) { hideN(SP_XY, 4); return false; } return true;
}

/* --- lane traffic ------------------------------------------------------- */
G(g_hedgehog) { int x = t / 5 - 12; if (prog > 62 && !t) return false; if (t % 300 > 220) x = (t - t % 300 + 220) / 5 - 12; else x = t / 5 - 12; x -= t / 300 * 0; xp(SP_XF, (uint8_t)(XF_HEDGE + (t % 300 > 220 ? 0 : (t / 12) & 1)), x, 236); if (x > 322) { hide(SP_XF); return false; } return true; }
G(g_mouse)                                                   /* cat chases mouse; then the mouse fetches friends */
{
    int u;
    if (t < 230) { xp(SP_XF, XF_MOUSE, t * 2 - 10, 234 - (t / 4 & 1)); xp(SP_XF + 1, (uint8_t)(XF_CATRUN + (t / 7 & 1)), t * 2 - 70, 235); return true; }
    if (t < 330) { hideN(SP_XF, 2); return true; }
    u = t - 330; if (!u) sfx(I_BOING, 80);
    xp(SP_XF + 1, (uint8_t)(XF_CATRUN + 2 + (u / 5 & 1)), 322 - u * 5 / 2, 235 - hop(u % 14, 14, 4)); xp(SP_XF, XF_MOUSE + 1, 360 - u * 5 / 2, 234 - (u / 3 & 1)); xp(SP_XF + 2, XF_MOUSE + 1, 374 - u * 5 / 2, 235 - ((u / 3 + 1) & 1)); xp(SP_XF + 3, XF_MOUSE + 1, 388 - u * 5 / 2, 234 - (u / 3 & 1));
    if (u > 165) { hideN(SP_XF, 4); return false; } return true;
}
G(g_ginger)                                                  /* run, run, as fast as you can */
{
    int u;
    if (t < 240) { xp(SP_XF + 1, (uint8_t)(XF_GINGER + (t / 5 & 1)), 330 - t * 2, 234 - (t / 5 & 1)); xp(SP_XF, (uint8_t)(XF_FOXL + (t / 6) % 3), 366 - t * 2, 235); return true; }
    u = t - 240; if (u < 120) { hideN(SP_XF, 2); return true; } u -= 120;
    if (!u) sfx(I_JING, 70);                                 /* they made friends */
    xp(SP_XF, (uint8_t)(XF_FOX + (u / 9) % 3), u - 24, 235 - (u / 9 & 1)); xp(SP_XF + 1, XF_GINGER, u - 18, 227 - (u / 9 & 1));
    if (u % 90 < 60) hearts(SP_XF + 2, 2, u, u - 14, 210); else hideN(SP_XF + 2, 2);
    if (u > 350) { hideN(SP_XF, 4); return false; } return true;
}
G(g_nutcracker)                                              /* the guard marches past, and salutes */
{
    uint8_t i; int m = t < 260 ? t : t < 420 ? 260 : t - 160;
    for (i = 0; i < 5; i++) xp(SP_XF + i, i == 4 ? (uint8_t)(XF_NUT + 2) : (uint8_t)(XF_NUT + (t < 260 || t >= 420 ? (t / 12) & 1 : 0)), m * 3 / 4 - 80 + i * 17, 233 - (t > 300 && t < 380 ? hop((t + i * 0) % 40, 40, 6) : 0));
    if ((t < 260 || t >= 420) && t % 24 == 0) sfx(I_CRUNCH, 42);
    if (t == 300 || t == 340) sfx(I_POP, 90);
    if (m * 3 / 4 > 410) { hideN(SP_XF, 5); return false; } return true;
}
G(g_sheep)                                                   /* counting them over the village sign */
{
    uint8_t i; int l = lift() / 2;
    for (i = 0; i < 6; i++) {
        int u = t - i * 90, x = 330 - u, h;
        if (u < 0 || x < -16) { hide(SP_XF + i); continue; }
        h = x > 118 && x < 188 ? hop(188 - x, 70, 34) : hop(u % 16, 16, 2);
        if (i == 5 && x < 152) {                             /* number six has already dropped off */
            int v = u - 178; h = v < 20 ? 34 - v * v / 12 : 0; x = 152;
            if (v == 20) { sfx(I_BOING, 100); }
            if (v < 300) { xp(SP_XF + 5, (uint8_t)(XF_SHEEP + (v < 20 ? 1 : 2)), x, 216 - l - h); if (v > 40) put(SP_XF + 6, XF_NOTE, 156 + sn(v / 4, 4), 200 - l - v % 60 / 3); continue; }
            hide(SP_XF + 6); x = 152 - (v - 300); h = hop(v % 16, 16, 2); if (x < -16) { hideN(SP_XF, 7); return false; }
        }
        if (h == 34) sfx(I_POP, 30);
        xp(SP_XF + i, (uint8_t)(XF_SHEEP + (h > 5)), x, 216 - l - h);
    }
    return t < 1400;
}
G(g_mole)
{
    int n = t / 70, u = t % 70; uint8_t i, k = (uint8_t)(n % 6);
    if (prog < 40) return false;
    if (n < 6) { if (!u) sfx(I_POP, 36); xp(SP_XF + k, u > 14 && u < 56 && n % 2 ? XF_MOUND + 1 : XF_MOUND, 60 + n * 34, 236 - (u < 8 ? 0 : 0)); if (n) xp(SP_XF + k - 1, XF_MOUND, 26 + n * 34, 236); return true; }
    if (t > 960) { hideN(SP_XF, 6); return false; }
    for (i = 0; i < 6; i++) xp(SP_XF + i, (uint8_t)(XF_MOUND + (t < 840 && i == (t / 40 * 5) % 6)), 60 + i * 34, 236 + (t > 860 ? (t - 860) / 8 : 0));
    return true;
}
G(g_snowroll)                                                /* the ball wins in the end */
{
    int x, y = 235; uint8_t s;
    if (prog < 44) return false;
    if (t < 420) { x = t / 2 - 10; s = t < 130 ? 0 : t < 290 ? 1 : 2; xp(SP_XF, gw(t), x, y); xp(SP_XF + 1, (uint8_t)(XF_RBALL + s), x + 11, y - (t / 9 & 1)); if (t == 130 || t == 290) sfx(I_CRUNCH, 50); return true; }
    if (t < 520) { xp(SP_XF, (uint8_t)(XF_GNOME + 1), 200 - (t > 480 ? (t / 3 & 1) : 0), y); xp(SP_XF + 1, XF_RBALL + 2, 211 - (t > 470 ? (t - 470) / 12 : 0), y); return true; }
    x = t - 520;
    if (x == 8) sfx(I_BOING, 120);
    xp(SP_XF + 1, XF_RBALL + 2, 207 - x * 2, y - (x / 6 & 1));                                /* rolls back, him included */
    if (x < 118) xp(SP_XF, (uint8_t)(XF_GFALL + (x / 6) % 3), 212 - x * 2, y - 5 - (x % 18 < 9 ? 8 : 0)); else hide(SP_XF);
    if (x > 122) { hideN(SP_XF, 2); return false; } return true;
}
G(g_jack)                                                    /* never open presents early */
{
    int y = 234;
    if (t == 58) sfx(I_POP, 80);
    if (t < 200) { xp(SP_XF + 1, XF_GIFT + 0, 150, t < 58 ? y - (58 - t) * 4 : y); xp(SP_XF, gw(t), t * 2 / 3 - 10, y); return true; }
    if (t < 300) { xp(SP_XF, XF_GNOME + 1, 126 + (t - 200) / 10, y - hop(t % 20, 20, 3)); xp(SP_XF + 1, XF_GIFT, 150 + (t / 3 & 1), y); return true; }
    if (t < 380) {
        int u = t - 300; if (!u) { sfx(I_BOING, 127); sfx(I_CRUNCH, 100); }
        xp(SP_XF + 1, XF_JACK, 150 - (u < 4), y); if (u < 60) xp(SP_XF, (uint8_t)(XF_GFALL + (u / 4) % 3), 136 - u * 3, y - hop(u, 60, 130)); else hide(SP_XF); return true;
    }
    if (t < 620) { xp(SP_XF + 1, XF_JACK, 150, y - (t / 8 & 1)); return true; }
    if (t < 800) { xp(SP_XF, (uint8_t)(t % 30 < 15 ? XF_GNOME2 + 1 : XF_GNOME2), t - 620 < 140 ? t - 630 : 130, y); xp(SP_XF + 1, XF_GIFT, 150, y); if (t == 621) sfx(I_POP, 70); return true; }   /* the next one, unsuspecting */
    { int u = t - 800; if (!u) { sfx(I_BOING, 127); }
      xp(SP_XF + 1, u < 70 ? XF_JACK : XF_GIFT, 150, y); if (u < 60) xp(SP_XF, (uint8_t)(XF_GNOME2 + u / 5 % 3), 136 - u * 3, y - hop(u, 60, 130)); else hide(SP_XF);
      if (u > 130) { xp(SP_XF + 1, XF_GIFT, 150 + (u - 130), y - hop((u - 130) % 20, 20, 12)); if (u % 20 == 10) sfx(I_BOING, 30); }
      if (u > 310) { hideN(SP_XF, 2); return false; } }
    return true;
}

/* --- gnomes about the yard --------------------------------------------- */
G(g_choir)
{
    uint8_t i; int l = lift() / 2, y = 201 - l, in = t < 344 ? (344 - t) / 2 : t > 1250 ? (t - 1250) / 2 : 0;
    for (i = 0; i < 4; i++) xp(SP_XY + i, in ? (i & 1 ? gw2(t) : gw(t)) : (uint8_t)((i & 1 ? XF_GNOME2 : XF_GNOME) + 1), 150 + i * 15 + in, y - (in ? 0 : hop((t + i * 12) % 48, 48, 3)));
    if (!in) for (i = 0; i < 3; i++) { int a = (t + i * 30) % 90; put(SP_XY + 4 + i, (uint8_t)(XF_NOTE + (i & 1)), 158 + i * 16 + sn(a / 2, 5), y - 22 - a / 3); } else hideN(SP_XY + 4, 3);
    if (in > 174) { hideN(SP_XY, 7); return false; } return true;
}
G(g_tower)                                                   /* three gnomes high; then gravity */
{
    uint8_t i; int y = 199 - lift() / 2, w;
    if (t < 240) { for (i = 0; i < 3; i++) { int x = t - 40 - i * 30, top = 158; xp(SP_XY + i, gw(t), x > top ? top : x, y); if (i && x >= top - 1) xp(SP_XY + i, XF_GNOME + 1, top, y - 13 * i); } return true; }
    if (t < 560) { w = (t - 240) / 30; for (i = 0; i < 3; i++) xp(SP_XY + i, (uint8_t)((i == 1 ? XF_GNOME2 : XF_GNOME) + (i == 2 && t % 20 < 10 ? 0 : 1)), 158 + sn(t / 2, w * i / 2), y - 13 * i); return true; }
    w = t - 560; if (!w) sfx(I_WHOOSH, 60);
    if (w < 40) { for (i = 0; i < 3; i++) xp(SP_XY + i, (uint8_t)(i ? XF_GFALL + (w / 6 + i) % 3 : XF_GNOME + 1), 158 + w * i / 2, y - (13 * i) * (40 - w) / 40 - hop(w, 40, i * 7)); if (w == 39) sfx(I_CRUNCH, 120); return true; }
    if (w < 160) { for (i = 1; i < 3; i++) xp(SP_XY + i, XF_GFALB, 158 + 20 * i, y); return true; }
    for (i = 0; i < 3; i++) xp(SP_XY + i, gw(t + i * 9), 158 + 20 * i - (w - 160) / 2, y);
    if (w > 640) { hideN(SP_XY, 3); return false; } return true;
}
G(g_fishing)                                                 /* first a boot, then more fish than gnome */
{
    int x = 186, y = 212;
    if (prog < 46) return false;
    t -= 160; if (t < 140) { xp(SP_XY, gw(t + 800), 186 - (140 - t) * 2 / 3, y); return true; }
    if (t < 440) { xp(SP_XY, XF_FISHER, x, y + (t % 70 < 6)); return true; }
    if (t < 540) { int u = t - 440; xp(SP_XY, XF_FISHER + 1, x, y); xp(SP_XY + 1, XF_CATCH, x + 20 - u / 8, y - hop(u < 40 ? u : 40, 40, 20) + (u > 40 ? 2 : 0)); if (!u) sfx(I_POP, 90); if (u == 40) sfx(I_CRUNCH, 50); return true; }
    if (t < 860) { xp(SP_XY, XF_FISHER, x, y + (t > 800 ? (t / 3 & 1) : 0)); return true; }
    { int u = t - 860; if (!u) { sfx(I_BOING, 110); hide(SP_XY + 1); }                       /* pulled right across the ice */
      if (u < 70) { xp(SP_XY, XF_GFALL, x + u, y + 2); xp(SP_XY + 2, XF_CATCH + 1, x + 16 + u, y + 2 - hop(u % 24, 24, 9)); return true; }
      if (u < 200) { xp(SP_XY, XF_GFALB, x + 70, y); xp(SP_XY + 2, XF_CATCH + 1, x + 84, y + 2 - hop(u % 24, 24, 9)); if (u % 24 == 0) sfx(I_POP, 40); return true; }
      hide(SP_XY + 2); xp(SP_XY, gw(u), x + 70 + (u - 200) / 2, y + 4); if (u > 420) { hide(SP_XY); return false; } }
    return true;
}
G(g_rocketgnome)                                             /* one giant leap for a gnome */
{
    int y = 206 - lift() / 2;
    if (t < 160) { xp(SP_XY, gw(t), t - 14, y); xp(SP_XY + 1, XF_GROCKET, 340, y); return true; }
    if (t < 250) { xp(SP_XY, XF_GROCKET, 146 + (t > 210 ? (t / 2 & 1) : 0), y); if (t > 190 && t % 5 == 0) spark(156, y - 4); return true; }
    if (t < 340) { int u = t - 250; if (!u) sfx(I_WHOOSH, 127); xp(SP_XY, XF_GROCKET, 146 + u / 6, y - u * u / 30); spark(156 + u / 6, y - u * u / 30); return true; }
    if (t < 400) { hide(SP_XY); if (t == 360) sfx(I_FIREWORK, 110); if (t >= 360 && t < 392) { static const uint8_t R[4] = {4, 9, 14, 18}; uint8_t f = (uint8_t)((t - 360) / 8); put(SP_XY + 1, (uint8_t)(XF_BURST + 4 + f), 166 - R[f], 26 - R[f]); } else hide(SP_XY + 1); return true; }
    { int u = t - 400, py = 20 + u / 3; if (py < y) { xp(SP_XY, XF_GCHUTE, 160 + sn(u / 8, 14), py); return true; }
      u -= (y - 20) * 3; if (!u) sfx(I_POP, 80); xp(SP_XY, gw(u), 160 - u / 2, y); if (u > 350) { hide(SP_XY); return false; } }
    return true;
}
G(g_yetiwine)                                                /* even a yeti gets cold feet */
{
    int l = lift() / 2, y = 199 - l, x = t < 400 ? 322 - t * 170 / 400 : t < 900 ? 152 : 152 + (t - 900) / 3;
    xp(SP_XY, (uint8_t)(XF_YETI + (t > 420 && t < 500 && (t / 14 & 1))), x, y - (t < 400 || t >= 900 ? (t / 12 & 1) : 0));
    if (t == 420) sfx(I_HOOT, 70);
    if (t > 520 && t < 900) { int u = (t - 520) % 95; put(SP_XY + 1, (uint8_t)(XF_CUP + (t >> 3 & 1)), 152, y - (u > 30 && u < 70 ? 16 : 10)); if (u == 32) sfx(I_POP, 24); } else hide(SP_XY + 1);
    if (t > 640 && t < 900) hearts(SP_XY + 2, 3, t, 158, y - 24); else hideN(SP_XY + 2, 3);
    if (x > 322) { hideN(SP_XY, 5); return false; } return true;
}
G(g_snowdance)                                               /* when nobody looks, the snowman goes for a drink */
{
    int x;
    if (prog < 50) return false;
    if (t < 60) x = t % 20 < 10 ? 1 : -1; else if (t < 360) x = -(t - 60) / 5; else if (t < 760) x = -60; else if (t < 1060) x = -60 + (t - 760) / 5; else { sm_x = sm_y = 0; hideN(SP_XY, 3); return false; }
    sm_x = (int8_t)x; sm_y = (int8_t)(-hop(t % 30, 30, t < 360 || t >= 760 ? 5 : 2));
    if (t % 30 == 29 && (t < 360 || t > 760)) sfx(I_CRUNCH, 24);
    if (t > 420 && t < 760) { put(SP_XY, (uint8_t)(XF_CUP + (t >> 3 & 1)), 150, 184 - lift()); if (t % 110 == 0) sfx(I_POP, 40); put(SP_XY + 1, XF_NOTE, 172 + sn(t / 5, 5), 168 - lift() - t % 60 / 3); } else hideN(SP_XY, 2);
    if (t == 740) hat_up = 60;
    return true;
}

/* --- far away ----------------------------------------------------------- */
G(g_kings)                                                   /* three wise men and their star */
{
    int x = 330 - t / 5; uint8_t i;
    if (!t && !dry()) return false;
    put(SP_CUTV, 0, occ_box[4][0], occ_box[4][1]);
    for (i = 0; i < 3; i++) { int c = x + i * 13; if (c > 99) xp(SP_XB + i, (uint8_t)(XF_KINGS + i), c, 131 - ((t / 14 + i) & 1)); else hide(SP_XB + i); }
    if (x > 100) put(SP_XS, (uint8_t)(XF_SPARK + (t / 22 & 1)), x - 8, 104); else hide(SP_XS);
    if (x < 70) { hideN(SP_XB, 3); hide(SP_XS); hide(SP_CUTV); return false; } return true;
}
G(g_handcar) { int x = 90 + t; put(SP_CUTV, 0, occ_box[4][0], occ_box[4][1]); xp(SP_XB, (uint8_t)(XF_HANDCAR + (t / 9 & 1)), x, 132); if (x > 322) { hide(SP_XB); hide(SP_CUTV); return false; } return true; }
G(g_aurora)                                                  /* rare, slow and silent */
{
    static int fade; uint8_t i;
    if (!t) { if (!dry() || wtime < 1500) return false; fade = 0; }
    if (!dry()) fade++;                                      /* the clouds come: lights out, one by one */
    for (i = 0; i < 4; i++) {
        int in = t < 60 * i ? 0 : 1, x = 4 + RX % 24 + i * 72 + sn(t / 14 + i * 7, 10), y = 6 + sn(t / 11 + i * 12, 7);
        if (in && t < 2300 - i * 60 && fade <= i * 30) xput(SP_XS + i, (uint8_t)(XF_AURORA + i % 4), x, y); else hide(SP_XS + i);
    }
    if (t == 60) sfx(I_MAGIC, 40);
    if (t > 2310 || fade > 100) { hideN(SP_XS, 4); return false; } return true;
}
G(g_balloon)
{
    int x = t / 4 - 28, y = 34 + RX % 28 + sn(t / 30, 10);
    xput(SP_XS, XF_BALLOON, x, y); if (t % 240 > 200 && t % 240 < 230 && t % 5 == 0) spark(x + 8 + rn(10), y + 46);
    if (x > 322) { hide(SP_XS); return false; } return true;
}
G(g_dragon)                                                  /* another greeting from chaos */
{
    int x = t - 30, y = 58 + RX % 28 + sn(t / 6, 10); bool f = t > 60 + RX / 2 && t < 125 + RX / 2;
    if (t % 40 == 0) sfx(I_WHOOSH, 40);
    xput(SP_XS, (uint8_t)(XF_DRAGON + (t / 14 & 1)), x, y); if (f) xput(SP_XS + 1, (uint8_t)(XF_FLAME + (t / 4 & 1)), x + 27, y + 12); else hide(SP_XS + 1);
    if (t == 61 + RX / 2) { sfx(I_FIREWORK, 90); owl_mood = 90; }
    if (x > 322) { hideN(SP_XS, 2); return false; } return true;
}
G(g_geese) { uint8_t i; int x = 340 - t * 2 / 3; for (i = 0; i < 7; i++) xput(SP_XS + i, (uint8_t)(XF_GOOSE + ((t / 10 + i) & 1)), x + (i + 1) / 2 * 11, 36 + RX % 44 + (i & 1 ? 1 : -1) * ((i + 1) / 2) * 5 + sn(t / 14, 5)); if (x < -44) { hideN(SP_XS, 7); return false; } return true; }
G(g_witch) { int x = 330 - t * 5 / 4, y = 26 + RX % 30 + sn(t / 5, 9); if (!t && !dry()) return false; xput(SP_XS, XF_WITCH, x, y); if (t % 7 == 0) spark(x + 10, y + 5); if (x < -14) { hide(SP_XS); return false; } return true; }
G(g_plane) { int x = t / 3 - 6; if (!t && !dry()) return false; xput(SP_XS, (uint8_t)(XF_PLANE + (t / 30 & 1)), x, 12 + RX % 30 - t / 90); if (x > 322) { hide(SP_XS); return false; } return true; }
G(g_micechoir)                                               /* three blind... no, two caroling mice on the counter */
{
    put(SP_XY, XF_MICE3, 124, t < 20 ? 184 + (20 - t) / 3 - hop(t, 20, 12) : t > 620 ? 184 + (t - 620) / 3 - hop(t - 620, 22, 12) : 184 - (t / 20 & 1)); { int a = t % 80; put(SP_XY + 1, (uint8_t)(XF_NOTE + (t / 80 & 1)), 130 + sn(a / 2, 5), 176 - a / 3); }
    if (t > 640) { hideN(SP_XY, 2); return false; } return true;
}

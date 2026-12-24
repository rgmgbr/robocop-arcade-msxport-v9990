/* machine.c (hw62f, hw63f, 2026-12-22): a small MSX turbo R with a V9990 for the judges of tools/v9k/sim: the R800 (openMSX 22's own instruction and memory costs: R800.hh), the slots
   and the RAM mapper, a 2 MiB Konami SCC cartridge, the V9958's two interrupts, a whole V9990 in P1 (memory, palette, LMMV and LMMM a dot at a time, VI, HI, the picture line by line),
   the SCC's channel 2, an OPL4's answers. No BIOS: the few calls the game makes are answered here (bios()).
   The two video chips have the same line length; the V9990's frame stands `ph90` lines behind the V9958's. A tick is 1 / 42.954540 MHz (openMSX's UC); an R800 cycle 6, a line 2,736.
   It is no proof of the real chips (docs/HW_V9990.md is); it tells what the code does, some forty times faster than the machine. machine.py compiles it. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define TK 6
#define LN 2736LL
#define FR 262
#define FT (LN * FR)
#define NSEG 32
#define MAXF 40000
#define MAXE 400000
#define MAXSND (1 << 22)                                    /* samples of the effects: 534 s from the power-on (1 << 20 up to step ots: 134 s, and what came after was not looked at) */

typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef uint64_t u64; typedef int64_t i64;

enum { B_, C_, D_, E_, H_, L_, F_, A_ };
#define SF 0x80
#define ZF 0x40
#define HF 0x10
#define PF 0x04
#define NF 0x02
#define CF 0x01

typedef struct { i64 t; u64 h, ha, hb; int n, tad; short a0, a1, b0, b1; short t0, t1, tn; u16 tpc; u8 tbk, on, onlat; u8 st[12]; } Frec;  /* a frame shown; t*: torn() */
typedef struct { i64 t; int frame; short line; u8 kind; u8 a, b; u8 bk; u16 pc; } Ev;                                                  /* what the chip was told */
/* the log (kinds.py): 'C' a command with its registers, 'W' and 'R' a run of bytes at P#0 (a its first address, n its length), each with the map and the round of that moment */
typedef struct { i64 t; u32 a, n; u16 pc; u8 k, map, rnd, bk, disp, drawn, busy, r[23]; } Lg;                                          /* busy: a command was running */
typedef struct { int map, rnd; u32 reg[29][2][256], sat[256], lin[128], opl[3][256][256]; i64 gap[3]; } Kn;                              /* one round's sums: registers, sprites, OPL4 */

typedef struct M {
    /* the CPU */
    u8 r[8], q[8]; u16 ix, iy, sp, pc; u8 iff, im, I, R, halt, eid;
    i64 t, nref; int lastpg;
    /* memory */
    u8 ram[NSEG][16384]; u8 bios[16384]; u8 ff[8192];
    u8 seg[4], a8, ss3; int bank[4];
    u8 *rm[8], *wm[8]; u8 ext[8];
    const u8 *rom;
    /* the V9958 */
    u8 r58[64], F, FH, r15, lat, latv; i64 tvdp, nvbl, nfh, f58; int pal58; i64 ph58;
    /* the PPI, the PSG, the timer */
    u8 portc, keys[16], joy, psgsel, psg[16]; i64 te6;
    /* the V9990 */
    u8 vram[0x80000], r90[64], pal[256], sel, noinc; u8 pend; i64 nln; int ln90, fr90; i64 ph90; u8 onlat; int latline;
    int cact, cop, clop, cwm, cfc, cdx, cdy, csx, csy, cnx, cny, cax, cay, carg, cddx, cddy; i64 ct; int cmdk; int cmask;
    u32 ver, lver[212], hver; u64 lh[212], la[212], lb[212]; int apre;
    /* the SCC's channel 2 */
    u8 scc[256]; u8 dfm; i64 z2; int zc, vol2; i64 nsmp; u8 *snd; int nsnd; int plays[4096][6]; int nplays;
    /* the OPL4 */
    int hasopl; u8 os[3], oreg[3][256], ost; i64 otm; u32 oad, wmir; u8 *omem; u64 ofh, owh; i64 ofn, own;
    /* the record */
    Frec *fr; int nfr; Ev *ev; int nev; int evall; u64 *ln; int lnmax, lnn;
    int capa, capb; u16 *cap; int ncap;
    u8 brk[65536]; int skipbrk; int brkpc, took; int wpc, wbk; int wn; i64 wt[32768];
    char fault[256]; int nf; char notes[4096];
    int stad[12];
    i64 maxdi, tdi; int maxdipc, dipc; i64 dilog[256][2]; int ndil;
    i64 steps;
    int slow, slowr; i64 lat90;
    /* m_set 22: the Y scrolls as openMSX takes them: R#18 and R#22 at the frame's start, line 234; R#17 or R#21 in the picture begins its layer anew from that line */
    int omy, oa, ob, loa[212], lob[212]; u8 h18, h22, l18[212], l22[212];
    /* torn(): the memory's bytes that changed while this frame was drawn, with what they held and who wrote; each line's registers and colours as it was drawn; the frames kept */
    Lg *lg, *lgr; int nlg, mlg, nkn; Kn *kn, *knc; i64 opt;
    int tear, tmin, nu, uover, tnc, tcf[64]; u32 ust[0x80000], ua[65536]; u8 uv[65536], ubk[65536]; u16 upc[65536], cpc; u8 cbk, lr[212][28], lp[212][256], lon[212]; u16 *tcap;
} M;

static void note(M *m, const char *s, int a, int b) {
    char x[160]; snprintf(x, sizeof x, "%s %X %X pc %04X t %.4f\n", s, a, b, m->pc, m->t / 42954540.0);
    if (strlen(m->notes) + strlen(x) < sizeof m->notes - 1) strcat(m->notes, x);
}
static void fault(M *m, const char *s, int a) { if (!m->nf++) snprintf(m->fault, sizeof m->fault, "%s %X pc %04X bank %02X %02X t %.4f", s, a, m->pc, m->bank[2], m->bank[3], m->t / 42954540.0); }

static void remap(M *m) {
    for (int p = 0; p < 4; p++) {
        int ps = m->a8 >> (2 * p) & 3, ss = m->ss3 >> (2 * p) & 3;
        for (int h = 0; h < 2; h++) {
            int k = 2 * p + h;
            m->wm[k] = 0; m->rm[k] = m->ff; m->ext[k] = 0;
            if (ps == 0 && p == 0) { m->rm[k] = m->bios + 8192 * h; m->ext[k] = 1; }
            else if (ps == 0) m->ext[k] = 1;
            else if (ps == 1 || ps == 2) { m->ext[k] = 2; if (ps == 1 && (p == 1 || p == 2)) m->rm[k] = (u8 *)m->rom + 8192 * m->bank[2 * (p - 1) + h]; }
            else if (ss == 0) { m->rm[k] = m->wm[k] = m->ram[m->seg[p] % NSEG] + 8192 * h; }
            else m->ext[k] = 1;
        }
    }
}

static inline void memcost(M *m, u16 a) {
    int k = a >> 13, pg = a >> 8;
    if (m->ext[k]) m->t += TK * (2 + m->ext[k]);
    else m->t += pg != m->lastpg ? 2 * TK : TK;
    m->lastpg = pg;
}
#ifdef COVER             /* (ot0) tools/v9k/ot0/deadrun.py: which bytes of the cartridge are fetched (1), read at A000h-BFFFh, where the far banks' code reads its own (2), and read elsewhere (4) */
static u8 COV[256 * 8192];
static inline void cov(M *m, u16 a, int k) { const u8 *p = m->rm[a >> 13] + (a & 8191); if (p >= m->rom && p < m->rom + sizeof COV) COV[p - m->rom] |= k == 1 ? 1 : a >> 13 == 5 ? 2 : 4; }
void *m_cover(void) { return COV; }
#else
#define cov(m, a, k)
#endif
static inline u8 rd(M *m, u16 a) { memcost(m, a); if (a == 0xFFFF && (m->a8 >> 6) == 3) return ~m->ss3; cov(m, a, 2); return m->rm[a >> 13][a & 8191]; }
static inline u8 pk(M *m, u16 a) { return m->rm[a >> 13][a & 8191]; }
#define MKN 16
static Kn *kn(M *m) {                                           /* this round's sums */
    int mp = pk(m, m->stad[1]), r = pk(m, m->stad[8]); if (m->knc && m->knc->map == mp && m->knc->rnd == r) return m->knc;
    for (int i = 0; i < m->nkn; i++) if (m->kn[i].map == mp && m->kn[i].rnd == r) return m->knc = &m->kn[i];
    m->knc = &m->kn[m->nkn < MKN ? m->nkn++ : MKN - 1]; m->knc->map = mp; m->knc->rnd = r; return m->knc;
}
static Lg *lognew(M *m, int k) {
    if (m->nlg >= m->mlg) { m->nlg++; return 0; }
    Lg *e = &m->lg[m->nlg++]; memset(e, 0, sizeof *e); e->t = m->t; e->k = k; e->pc = m->pc; e->bk = m->bank[3]; e->map = pk(m, m->stad[1]); e->rnd = pk(m, m->stad[8]);
    e->disp = m->r90[8] >> 7; e->drawn = m->ln90 < 212; e->busy = m->cact; return e;
}
static void logrun(M *m, int k, u32 a) {
    Lg *e = m->lgr; if (e && e->k == k && e->a + e->n == a) { e->n++; e->drawn |= m->ln90 < 212; e->busy |= m->cact; return; }
    if ((e = m->lgr = lognew(m, k))) { e->a = a; e->n = 1; }
}
static void logopl(M *m, int b, int r, u8 v) { Kn *q = kn(m); q->opl[b][r][v]++; i64 d = m->t - m->opt; if (m->opt && (!q->gap[b] || d < q->gap[b])) q->gap[b] = d; m->opt = m->t; }
static void logsat(M *m) {                                      /* the sprites as this frame showed them: their attribute byte, how many share a line */
    if (!(m->r90[8] & 0x80)) return; Kn *q = kn(m); const u8 *s = m->vram + 0x3FE00; int ln[212] = {0}, mx = 0;
    for (int i = 0; i < 125; i++, s += 4) { int in = 0, x = s[2] | (s[3] & 3) << 8; if (s[3] & 0x10) continue; for (int j = 1; j <= 16; j++) { int l = (s[0] + j) & 255; if (l < 212) { in = 1; ln[l]++; } } if (in && (x < 256 || x > 1008)) q->sat[s[3] & 0xFC]++; }
    for (int l = 0; l < 212; l++) if (ln[l] > mx) mx = ln[l]; q->lin[mx > 127 ? 127 : mx]++;
}

static void scc2(M *m, i64 t) {                              /* channel 2's samples played till t */
    if (m->z2 < 0) return;
    while (m->z2 + m->nsmp * 2 * LN <= t) {
        if (m->nsnd < MAXSND) { m->snd[m->nsnd++] = m->scc[0x40 + (m->nsmp & 31)]; if (m->nsnd == MAXSND) note(m, "the record of the effects is full", 0, 0); }
        m->nsmp++;
    }
}
static void play_end(M *m) { if (m->nplays) { int *p = m->plays[m->nplays - 1]; if (p[2] < 0) { p[2] = m->nsnd; p[5] = (int)(m->t / LN); } } }
static void cartwr(M *m, u16 a, u8 v) {
    int z = a >> 12 & 15;
    if ((a & 0x1800) == 0x1000 && z >= 5 && z <= 11) { m->bank[(a - 0x4000) >> 13] = v; remap(m); return; }
    if (a >= 0x9800 && a < 0xA000) {
        if ((m->bank[2] & 63) != 63) { fault(m, "a write to the ROM", a); return; }
        int k = a & 255;
        if (k >= 0x40 && k < 0x60) scc2(m, m->t);
        if ((k == 0x84 || k == 0x85) && (m->dfm & 0x20)) {   /* position 0 */
            scc2(m, m->t); play_end(m); m->z2 = m->t; m->nsmp = 0;
        }
        if (k == 0x8C) {
            scc2(m, m->t);
            if (v && !m->vol2) { play_end(m); if (m->nplays < 4096) { int *p = m->plays[m->nplays++]; p[0] = m->stad[11] ? pk(m, m->stad[11]) : 0; p[1] = m->nsnd; p[2] = -1; p[3] = (int)m->nsmp; p[4] = (int)(m->t / LN); p[5] = 0; } }
            if (!v && m->vol2) play_end(m);
            m->vol2 = v;
        }
        if (k == 0xE0) m->dfm = v;
        m->scc[k] = v; return;
    }
    fault(m, "a write to the cartridge", a);
}
static inline void wr(M *m, u16 a, u8 v) {
    memcost(m, a);
    if (a == 0xFFFF && (m->a8 >> 6) == 3) { m->ss3 = v; remap(m); return; }
    u8 *p = m->wm[a >> 13];
    if (p) { p[a & 8191] = v; return; }
    if (m->ext[a >> 13] == 2) cartwr(m, a, v);
    else fault(m, "a write to no RAM", a);
}
static inline u8 fetch(M *m) { u16 a = m->pc++; memcost(m, a); cov(m, a, 1); return m->rm[a >> 13][a & 8191]; }
static inline u16 fetch16(M *m) { u8 l = fetch(m); return l | fetch(m) << 8; }

/* --- the V9990 */
static inline int nib(const u8 *v, u32 a, int x) { u8 d = v[a]; return x & 1 ? d & 15 : d >> 4; }
static void render(M *m, int y, u16 *o) {
    const u8 *r = m->r90, *v = m->vram; u16 P[64];
    for (int i = 0; i < 64; i++) P[i] = (m->pal[4 * i] & 31) << 10 | (m->pal[4 * i + 1] & 31) << 5 | (m->pal[4 * i + 2] & 31);
    u16 bd = P[r[15] & 63];
    int on = m->latline < 0 ? r[8] >> 7 : m->onlat;
    if (!on) { for (int x = 0; x < 256; x++) o[x] = bd; return; }
    int ax = (r[19] & 7) + 8 * r[20], ay = r[17] + 256 * ((m->omy ? m->h18 : r[18]) & 31) - (m->omy ? m->oa : 0), bx = (r[23] & 7) + 8 * r[24], by = r[21] + 256 * ((m->omy ? m->h22 : r[22]) & 31) - (m->omy ? m->ob : 0);
    int t = r[18] >> 6, rm = (t == 1 || t == 3) ? 255 : 511;
    int px = (r[27] & 3) ? (r[27] & 3) << 6 : 256, py = (r[27] & 12) ? (r[27] & 12) << 4 : 256;
    if (y >= py) px = 0;
    int off = r[13] & 15, pa = (off & 3) << 4, pb = (off & 12) << 2;
    int da = (ay & ~rm & 511) + ((y + ay) & rm), db = (y + by) & 511;
    u8 info[256];
    for (int x = 0; x < 256; x++) {
        int X = (x + ax) & 511; u32 n = 0x7C000 + (da / 8 * 64 + X / 8) * 2; int nm = (v[n] | v[n + 1] << 8) & 0x1FFF;
        int a = nib(v, (nm / 32) * 1024 + (da & 7) * 128 + (nm % 32) * 4 + (X & 7) / 2, X);
        X = (x + bx) & 511; n = 0x7E000 + (db / 8 * 64 + X / 8) * 2; nm = (v[n] | v[n + 1] << 8) & 0x1FFF;
        int b = nib(v, 0x40000 + (((nm / 32) * 1024 + (db & 7) * 128 + (nm % 32) * 4 + (X & 7) / 2) & 0x3FFFF), X);
        int f, bk; u16 pf, pk_;
        if (x < px) { f = a; pf = P[pa + a]; bk = b; pk_ = P[pb + b]; } else { f = b; pf = P[pb + b]; bk = a; pk_ = P[pa + a]; }
        o[x] = f ? pf : bk ? pk_ : bd; info[x] = f ? 1 : 0;
    }
    if (r[8] & 0x40) return;
    int k = 0; u32 base = (r[25] & 0x0E) << 14;
    for (int s = 0; s < 125 && k < 16; s++) {
        const u8 *a = v + 0x3FE00 + 4 * s; int sy = (a[0] + 1) & 255, d = (y - sy) & 255;
        if (d >= 16) continue;
        k++;
        if (a[3] & 0x10) continue;
        int x = a[2] | (a[3] & 3) << 8; if (x >= 1008) x -= 1024;
        int lev = a[3] & 0x20 ? 1 : 2, pl = a[3] >> 6 << 4; u32 q = base + (a[1] >> 4) * 2048 + (a[1] & 15) * 8 + d * 128;
        for (int i = 0; i < 16; i++, x++) {
            if (x < 0 || x > 255) continue;
            int c = nib(v, (q + i / 2) & 0x7FFFF, i);
            if (c) { if (info[x] < lev) o[x] = P[pl + c]; info[x] = 2; }
        }
    }
}
static inline void keep(M *m, u32 a, u16 pc, u8 bk) {          /* a byte of the V9990's memory is about to change (what changes with the display off at once is free) */
    if (!m->tear || m->ln90 >= 212 || m->ust[a] == (u32)m->fr90 + 1 || (m->latline < 0 && !(m->r90[8] & 0x80))) return;
    m->ust[a] = m->fr90 + 1; if (m->nu == 65536) { m->uover++; return; }
    m->upc[m->nu] = pc; m->ubk[m->nu] = bk; m->ua[m->nu] = a; m->uv[m->nu++] = m->vram[a];
}
static u64 hash(const u16 *o) { u64 h = 1469598103934665603ULL; const u64 *p = (const u64 *)o; for (int i = 0; i < 64; i++) { h ^= p[i]; h *= 0x9E3779B97F4A7C15ULL; h ^= h >> 29; } return h; }

static inline void dot(M *m, int x, int y, int src) {        /* src: 4 bits */
    u32 a = ((x >> 1) & 127) + (y & 2047) * 128; int b = x & 0x200, wm = b ? m->cwm >> 8 : m->cwm & 255; a |= b ? 0x40000 : 0;
    if ((m->clop & 16) && !src) return;
    int sh = x & 1 ? 0 : 4; u8 d = m->vram[a]; int dn = d >> sh & 15, o = 0, l = m->clop;
    if (l & 8) o |= src & dn; if (l & 4) o |= src & ~dn; if (l & 2) o |= ~src & dn; if (l & 1) o |= ~src & ~dn;
    u8 mk = (15 << sh) & wm; u8 n = (d & ~mk) | ((o & 15) << sh & mk);
    if (n != d) { keep(m, a, m->cpc, m->cbk); m->vram[a] = n; m->ver++; }
}
static int indisp(M *m) { return m->ln90 < 212 && (m->latline < 0 ? m->r90[8] >> 7 : m->onlat); }
static void csync(M *m, i64 t) {
    if (!m->cact) return;
    int d = indisp(m) ? (m->r90[8] & 0x40 ? 25 : 56) : 9; if (m->cop == 4) d = indisp(m) ? (m->r90[8] & 0x40 ? 52 : 115) : 18;
    if (m->cmdk != 100) d = d * m->cmdk / 100;
    while (m->cact && m->ct + d <= t) {
        m->ct += d;
        if (m->cop == 2) dot(m, m->cdx, m->cdy, (m->cdx & 0x200 ? m->cfc >> 8 : m->cfc) >> (m->cdx & 1 ? 0 : 4) & 15);
        else {
            u32 a = ((m->csx >> 1) & 127) + (m->csy & 2047) * 128 + (m->csx & 0x200 ? 0x40000 : 0);
            dot(m, m->cdx, m->cdy, m->vram[a] >> (m->csx & 1 ? 0 : 4) & 15);
            m->csx += m->cddx;
        }
        m->cdx += m->cddx;
        if (!--m->cax) {
            m->cax = m->cnx; m->cdx -= m->cnx * m->cddx; m->csx -= m->cnx * m->cddx; m->cdy += m->cddy; m->csy += m->cddy;
            if (!--m->cay) { m->cact = 0; m->pend |= 4; }
        }
    }
}
static void event(M *m, int kind, int a, int b) {
    int l = m->ln90; int mid = l < 212;
    if (!m->evall && !mid && kind != 'P') return;
    if (m->nev < MAXE) { Ev *e = &m->ev[m->nev++]; e->t = m->t; e->frame = m->fr90; e->line = l; e->kind = kind; e->a = a; e->b = b; e->pc = m->pc; e->bk = m->bank[3]; }
}
static void cstart(M *m) {
    u8 *r = m->r90; m->lgr = 0; if (m->lg) { Lg *e = lognew(m, 'C'); if (e) memcpy(e->r, r + 32, 21); }
    if (m->cact) { note(m, "a command over another", m->cop, r[52]); m->cact = 0; }
    m->cop = r[52] >> 4; if (m->cop != 2 && m->cop != 4) { if (m->cop) note(m, "a command unknown", r[52], 0); return; }
    m->csx = r[32] | (r[33] & 7) << 8; m->csy = r[34] | (r[35] & 15) << 8; m->cdx = r[36] | (r[37] & 7) << 8; m->cdy = r[38] | (r[39] & 15) << 8;
    m->cnx = r[40] | (r[41] & 15) << 8; m->cny = r[42] | (r[43] & 15) << 8; if (!m->cnx) m->cnx = 2048; if (!m->cny) m->cny = 4096;
    m->cddx = r[44] & 4 ? -1 : 1; m->cddy = r[44] & 8 ? -1 : 1; m->clop = r[45]; m->cwm = r[46] | r[47] << 8; m->cfc = r[48] | r[49] << 8;
    if ((m->cdx & 0x200 ? 0xFF00 : 0x00FF) != m->cwm) note(m, "a mask not the layer's", m->cwm, m->cdx);
    m->cax = m->cnx; m->cay = m->cny; m->cact = 1; m->ct = m->t; m->pend &= ~4; m->cpc = m->pc; m->cbk = m->bank[3];
    event(m, 'C', m->cop, m->cdx & 0x200 ? 1 : 0);
}
static void regw(M *m, int r, u8 v) {
    csync(m, m->t);
    if (r <= 28 && r >= 6) { if (m->r90[r] != v || m->evall) event(m, 'R', r, v); if (m->r90[r] != v && r != 9 && r != 10 && r != 11 && r != 14) m->ver++; }
    if (m->omy && (r == 17 || r == 21) && m->r90[r] != v && indisp(m)) *(r == 17 ? &m->oa : &m->ob) = m->ln90;
    m->r90[r] = v; if (m->lg) { if (r <= 5) m->lgr = 0; if (r <= 28) kn(m)->reg[r][m->cact ? 1 : 0][v]++; }
    if (r == 52) cstart(m);
}
static void out90(M *m, int p, u8 v) {
    switch (p) {
    case 0: { csync(m, m->t); u32 a = m->r90[0] | m->r90[1] << 8 | (m->r90[2] & 7) << 16; if (m->lg) logrun(m, 'W', a); if (m->vram[a] != v) { keep(m, a, m->pc, m->bank[3]); m->vram[a] = v; m->ver++; }
              if (!(m->r90[2] & 0x80)) { a = (a + 1) & 0x7FFFF; m->r90[0] = a; m->r90[1] = a >> 8; m->r90[2] = (m->r90[2] & 0x80) | a >> 16; } break; }
    case 1: { int q = m->r90[14]; event(m, 'P', q, v); if (m->pal[q] != v) { m->pal[q] = v; m->ver++; csync(m, m->t); }
              m->r90[14] = (q & 3) == 2 ? q + 2 : (q & 3) == 3 ? q : q + 1; break; }
    case 3: { int r = m->sel & 63; regw(m, r, v); if (!(m->sel & 0x80)) m->sel = (m->sel & 0xC0) | ((r + 1) & 63); break; }
    case 4: m->sel = v; break;
    case 6: m->pend &= ~v; break;
    case 7: case 15: break;
    default: note(m, "V9990 port out", p, v);
    }
}
static u8 in90(M *m, int p) {
    csync(m, m->t);
    switch (p) {
    case 0: { u32 a = m->r90[3] | m->r90[4] << 8 | (m->r90[5] & 7) << 16; u8 d = m->vram[a]; if (m->lg) logrun(m, 'R', a); if (!(m->r90[5] & 0x80)) { a = (a + 1) & 0x7FFFF; m->r90[3] = a; m->r90[4] = a >> 8; m->r90[5] = (m->r90[5] & 0x80) | a >> 16; } return d; }
    case 1: { int q = m->r90[14]; u8 d = m->pal[q]; m->r90[14] = (q & 3) == 2 ? q + 2 : q + 1; return d; }
    case 5: { i64 x = m->t - (m->nln - LN); return (m->ln90 >= 212 ? 0x40 : 0) | (x > LN * 3 / 4 ? 0x20 : 0) | m->cact; }
    case 6: return m->pend;
    }
    note(m, "V9990 port in", p, 0); return 0xFF;
}
static void swapu(M *m) { for (int i = 0; i < m->nu; i++) { u8 x = m->vram[m->ua[i]]; m->vram[m->ua[i]] = m->uv[i]; m->uv[i] = x; } }
static void lineas(M *m, int y, u16 *o) {
    memcpy(m->r90, m->lr[y], 28); memcpy(m->pal, m->lp[y], 256); m->onlat = m->lon[y]; m->h18 = m->l18[y]; m->h22 = m->l22[y]; m->oa = m->loa[y]; m->ob = m->lob[y]; render(m, y, o);
}
/* the frame just drawn, line by line with its own registers and colours, from the memory as it stood at its first line: a line that was drawn otherwise was written while the picture was
   drawn. t0, t1, tn: the first and the last such line, how many; tpc, tbk, tad: who wrote (the command's own OUT) and where, the first byte that changes line t0 by itself (tpc FFFFh: none) */
static void torn(M *m, Frec *f) {
    f->t0 = f->t1 = -1;
    if (!m->tear || !m->nu) { m->nu = 0; return; }
    u8 r[64], p[256]; u16 o[256]; int on = m->onlat, la = m->latline, h1 = m->h18, h2 = m->h22, oa = m->oa, ob = m->ob; memcpy(r, m->r90, 64); memcpy(p, m->pal, 256);
    swapu(m); m->latline = 0;
    for (int y = 0; y < 212; y++) { lineas(m, y, o); if (hash(o) != m->lh[y]) { if (f->t0 < 0) f->t0 = y; f->t1 = y; f->tn++; } }
    int keepit = f->tn && m->tcap && m->tnc < 64 && f->tn >= m->tmin;
    if (keepit) for (int y = 0; y < 212; y++) lineas(m, y, m->tcap + m->tnc * 2 * 212 * 256 + y * 256);
    swapu(m);
    if (keepit) { for (int y = 0; y < 212; y++) lineas(m, y, m->tcap + (m->tnc * 2 + 1) * 212 * 256 + y * 256); m->tcf[m->tnc++] = m->nfr - 1; }
    if (f->tn) {
        lineas(m, f->t0, o); u64 h = hash(o); f->tpc = 0xFFFF;
        for (int i = 0; i < m->nu && f->tpc == 0xFFFF; i++) {
            u8 x = m->vram[m->ua[i]]; m->vram[m->ua[i]] = m->uv[i]; render(m, f->t0, o); m->vram[m->ua[i]] = x;
            if (hash(o) != h) { f->tpc = m->upc[i]; f->tbk = m->ubk[i]; f->tad = m->ua[i]; }
        }
    }
    memcpy(m->r90, r, 64); memcpy(m->pal, p, 256); m->onlat = on; m->latline = la; m->h18 = h1; m->h22 = h2; m->oa = oa; m->ob = ob; m->nu = 0;
}
static void frame_end(M *m) {                                 /* the picture's end (line 212's start) */
    if (m->nfr >= MAXF) return;
    Frec *f = &m->fr[m->nfr++]; memset(f, 0, sizeof *f); f->t = m->nln; f->n = m->fr90; f->a0 = f->b0 = -1; f->on = m->r90[8] >> 7; f->onlat = m->onlat;
    if (m->ver != m->hver) { u16 o[256]; for (int y = 0; y < 212; y++) { render(m, y, o); m->lb[y] = hash(o); } } else memcpy(m->lb, m->la, sizeof m->lb);
    u64 h = 7, ha = 7, hb = 7;
    for (int y = 0; y < 212; y++) {
        h = (h ^ m->lh[y]) * 0x100000001B3ULL; h ^= h >> 31; ha = (ha ^ m->la[y]) * 0x100000001B3ULL; ha ^= ha >> 31; hb = (hb ^ m->lb[y]) * 0x100000001B3ULL; hb ^= hb >> 31;
        if (m->lh[y] != m->la[y]) { if (f->a0 < 0) f->a0 = y; f->a1 = y; }
        if (m->lh[y] != m->lb[y]) { if (f->b0 < 0) f->b0 = y; f->b1 = y; }
    }
    f->h = h; f->ha = ha; f->hb = hb;
    if (m->ln && m->lnn < m->lnmax) memcpy(m->ln + 212 * m->lnn++, m->lh, 212 * 8);
    for (int i = 0; i < 11; i++) f->st[i] = m->stad[i] ? pk(m, m->stad[i]) : 0;
    torn(m, f);
}
static void line90(M *m) {                                    /* a line of the V9990's begins (at nln) */
    csync(m, m->nln);
    if (++m->ln90 == FR) { m->ln90 = 0; m->fr90++; }
    i64 t = m->nln; m->nln += LN; int l = m->ln90; u16 o[256];
    if (l == 234 && m->omy) { if (m->h18 != m->r90[18] || m->h22 != m->r90[22] || m->oa || m->ob) m->ver++; m->h18 = m->r90[18]; m->h22 = m->r90[22]; m->oa = m->ob = 0; }
    if (l == (m->latline < 0 ? 0 : m->latline)) { u8 n = m->r90[8] >> 7; if (m->latline >= 0 && n != m->onlat) m->ver++; m->onlat = n; }
    if (l == 0) {
        if (m->ver != m->hver) { for (int y = 0; y < 212; y++) { render(m, y, o); m->la[y] = m->lh[y] = hash(o); m->lver[y] = m->ver; } }
        else for (int y = 0; y < 212; y++) { m->la[y] = m->lh[y]; }
        m->hver = m->ver;
        if (m->hver != m->ver) for (int y = 0; y < 212; y++) m->la[y] = m->lh[y];
    }
    if (l < 212) {
        if (m->lver[l] != m->ver) { render(m, l, o); m->lh[l] = hash(o); m->lver[l] = m->ver; }
        if (m->tear) { m->l18[l] = m->h18; m->l22[l] = m->h22; m->loa[l] = m->oa; m->lob[l] = m->ob; memcpy(m->lr[l], m->r90, 28); memcpy(m->lp[l], m->pal, 256); m->lon[l] = m->latline < 0 ? m->r90[8] >> 7 : m->onlat; }
        if (m->cap && m->fr90 >= m->capa && m->fr90 < m->capb) { render(m, l, o); memcpy(m->cap + (m->fr90 - m->capa) * 212 * 256 + l * 256, o, 512); }
    }
    if (l == 212) { if (m->lg) logsat(m); m->pend |= 1; frame_end(m); for (int y = 0; y < 212; y++) if (m->lver[y] != m->ver) { m->lver[y] = m->ver; m->lh[y] = m->lb[y]; } if (m->ver != m->hver) m->hver = m->ver; }
    if (l == ((m->r90[10] | (m->r90[11] & 3) << 8) & 1023) && !(m->r90[11] & 0x80)) m->pend |= 2;
    (void)t;
}

/* --- the V9958 */
static void armfh(M *m) {
    int f = m->pal58 ? 313 : 262; int l = (m->r58[19] - m->r58[23]) & 255; i64 n = m->f58 + l * LN + LN * 9 / 10;
    while (n <= m->t) n += f * LN;
    m->nfh = n;
}
static void w58(M *m, u8 v) {
    if (!m->lat) { m->latv = v; m->lat = 1; return; }
    m->lat = 0;
    if (!(v & 0x80)) return;
    int r = v & 63; m->r58[r] = m->latv;
    if (r == 15) m->r15 = m->latv & 15; else if (r == 19 || r == 23) armfh(m);
}
static u8 r58(M *m) {
    m->lat = 0;
    if (m->r15 == 0) { u8 v = m->F << 7; m->F = 0; return v; }
    if (m->r15 == 1) { u8 v = m->FH | 4; m->FH = 0; return v; }
    if (m->r15 == 2) { i64 x = m->t - m->f58; int l = (int)(x / LN) % 262; return 0x8C | (l >= 212 ? 0x40 : 0) | (x % LN > LN * 3 / 4 ? 0x20 : 0); }
    return 0xFF;
}
static void vdpwait(M *m) { i64 n = m->tvdp + 62 * TK; if (m->t < n) m->t = n; m->tvdp = m->t; }

static void outp(M *m, u16 bc, u8 v) {
    int p = bc & 255;
    if ((p & 0xF0) == 0x60) { if (m->lat90) m->t += m->lat90; out90(m, p & 15, v); return; }
    switch (p) {
    case 0x98: vdpwait(m); return;
    case 0x99: vdpwait(m); w58(m, v); return;
    case 0x9A: case 0x9B: vdpwait(m); note(m, "V9958 port", p, v); return;
    case 0xA0: m->psgsel = v & 15; return;
    case 0xA1: m->psg[m->psgsel] = v; return;
    case 0xA8: m->a8 = v; remap(m); return;
    case 0xAA: m->portc = v; return;
    case 0xAB: return;
    case 0xE6: m->te6 = m->t; return;
    case 0xFC: case 0xFD: case 0xFE: case 0xFF: m->seg[p - 0xFC] = v; remap(m); return;
    case 0xC4: case 0xC6: case 0xC0: case 0xC2: m->os[p >> 1 & 1] = v; return;
    case 0xC5: case 0xC7: case 0xC1: case 0xC3: { int b = p >> 1 & 1; if (!m->hasopl) return; if (m->lg) logopl(m, b, m->os[b], v); m->oreg[b][m->os[b]] = v; m->ofh = (m->ofh ^ (b << 16 | m->os[b] << 8 | v)) * 0x100000001B3ULL; m->ofn++;
        if (!b && m->os[0] == 4) { if (v & 0x80) m->ost = 0; else if (v & 1) m->otm = m->t + (i64)((256 - m->oreg[0][2]) * 80.8 * 42.95454); else m->otm = 0; } return; }
    case 0x7E: m->os[2] = v; return;
    case 0x7F: { if (!m->hasopl) return; int r = m->os[2]; if (m->lg) logopl(m, 2, r, v); m->owh = (m->owh ^ (r << 8 | v)) * 0x100000001B3ULL; m->own++; m->oreg[2][r] = v; if (r == 3) m->oad = (m->oad & 0xFFFF) | (v & 0x3F) << 16; if (r == 4) m->oad = (m->oad & 0x3F00FF) | v << 8; if (r == 5) m->oad = (m->oad & 0x3FFF00) | v;
        if (r == 6) { if (m->oad >= 0x200000 && (m->wmir || m->oad < 0x240000)) m->omem[(m->oad - 0x200000) & (m->wmir ? m->wmir : 0x3FFFF)] = v; m->oad = (m->oad + 1) & 0x3FFFFF; } return; }
    case 0xB4: case 0xB5: case 0x41: case 0x40: case 0xE4: case 0xE5: case 0xA5: case 0xA4: case 0xA7: return;
    }
    note(m, "port out", p, v);
}
static u8 inp(M *m, u16 bc) {
    int p = bc & 255;
    if ((p & 0xF0) == 0x60) { if (m->lat90) m->t += m->lat90; return in90(m, p & 15); }
    switch (p) {
    case 0x98: vdpwait(m); return 0;
    case 0x99: vdpwait(m); return r58(m);
    case 0xA2: return m->psgsel == 14 ? (m->psg[15] & 0x40 ? 0x3F : m->joy) | 0x40 : m->psg[m->psgsel];
    case 0xA8: return m->a8;
    case 0xA9: return m->keys[m->portc & 15];
    case 0xAA: return m->portc;
    case 0xE6: return ((m->t - m->te6) / 168) & 255;
    case 0xE7: return ((m->t - m->te6) / 168) >> 8 & 255;
    case 0xFC: case 0xFD: case 0xFE: case 0xFF: return m->seg[p - 0xFC] | 0xE0;
    case 0xC4: case 0xC0: case 0xC6: case 0xC2: if (!m->hasopl) return 0xFF; if (m->otm && m->t >= m->otm && !(m->oreg[0][4] & 0x40)) { m->ost |= 0xC0; } return m->ost;
    case 0xC5: case 0xC7: case 0xC1: case 0xC3: return m->hasopl ? m->oreg[p >> 1 & 1][m->os[p >> 1 & 1]] : 0xFF;
    case 0x7F: if (!m->hasopl) return 0xFF; if (m->os[2] == 2) return 0x20 | (m->oreg[2][2] & 0x1F); if (m->os[2] == 6) { u8 v = m->oad >= 0x200000 && (m->wmir || m->oad < 0x240000) ? m->omem[(m->oad - 0x200000) & (m->wmir ? m->wmir : 0x3FFFF)] : 0xFF; m->oad = (m->oad + 1) & 0x3FFFFF; return v; } return m->oreg[2][m->os[2]];
    case 0x7E: return 0xFF;
    case 0xB5: return 0xFF;
    }
    note(m, "port in", p, 0); return 0xFF;
}
static i64 nextev(M *m) { i64 n = m->nvbl; if (m->nfh < n) n = m->nfh; if (m->nln < n) n = m->nln; return n; }
static void events(M *m) {
    for (;;) {
        i64 n = nextev(m); if (n > m->t) return;
        if (n == m->nln) line90(m);
        else if (n == m->nvbl) { m->F = 1; int f = m->pal58 ? 313 : 262; m->f58 += f * LN; m->pal58 = m->r58[9] >> 1 & 1; m->nvbl = m->f58 + (m->r58[9] & 0x80 ? 212 : 192) * LN; }
        else { m->FH = 1; m->nfh += (m->pal58 ? 313 : 262) * LN; }
    }
}

/* --- the CPU */
#define r8 m->r
#define rA m->r[A_]
#define rF m->r[F_]
#define rB m->r[B_]
#define rC m->r[C_]
#define BC (m->r[B_] << 8 | m->r[C_])
#define DE (m->r[D_] << 8 | m->r[E_])
#define HL (m->r[H_] << 8 | m->r[L_])
#define SBC_(v) do { u16 z_ = (v); m->r[B_] = z_ >> 8; m->r[C_] = z_; } while (0)
#define SDE(v) do { u16 z_ = (v); m->r[D_] = z_ >> 8; m->r[E_] = z_; } while (0)
#define SHL(v) do { u16 z_ = (v); m->r[H_] = z_ >> 8; m->r[L_] = z_; } while (0)
static u8 szp[256];
static void inittab(void) { for (int i = 0; i < 256; i++) { int p = 0; for (int j = 0; j < 8; j++) p ^= i >> j & 1; szp[i] = (i & 0x80) | (i ? 0 : ZF) | (p ? 0 : PF); } }
static inline void push(M *m, u16 v) { wr(m, --m->sp, v >> 8); wr(m, --m->sp, v); }
static inline u16 pop(M *m) { u8 l = rd(m, m->sp++); return l | rd(m, m->sp++) << 8; }
static void alu(M *m, int op, u8 v) {
    int a = rA, c = rF & CF, r;
    switch (op) {
    case 0: case 1: r = a + v + (op ? c : 0); rF = (r & 0x80) | ((r & 255) ? 0 : ZF) | ((a ^ v ^ r) & HF) | (((a ^ r) & (v ^ r) & 0x80) >> 5) | (r >> 8 & 1); rA = r; break;
    case 2: case 3: case 7: r = a - v - (op == 3 ? c : 0); rF = (r & 0x80) | ((r & 255) ? 0 : ZF) | ((a ^ v ^ r) & HF) | (((a ^ v) & (a ^ r) & 0x80) >> 5) | NF | (r >> 8 & 1); if (op != 7) rA = r; break;
    case 4: rA &= v; rF = szp[rA] | HF; break;
    case 5: rA ^= v; rF = szp[rA]; break;
    case 6: rA |= v; rF = szp[rA]; break;
    }
}
static u8 rot(M *m, int y, u8 v) {
    int c = 0; u8 r = 0;
    switch (y) {
    case 0: c = v >> 7; r = v << 1 | c; break; case 1: c = v & 1; r = v >> 1 | c << 7; break; case 2: c = v >> 7; r = v << 1 | (rF & CF); break; case 3: c = v & 1; r = v >> 1 | (rF & CF) << 7; break;
    case 4: c = v >> 7; r = v << 1; break; case 5: c = v & 1; r = v >> 1 | (v & 0x80); break; case 6: c = v >> 7; r = v << 1; break; case 7: c = v & 1; r = v >> 1; break;
    }
    rF = szp[r] | c; return r;
}
static int cond(M *m, int y) { switch (y) { case 0: return !(rF & ZF); case 1: return rF & ZF; case 2: return !(rF & CF); case 3: return rF & CF; case 4: return !(rF & PF); case 5: return rF & PF; case 6: return !(rF & SF); } return rF & SF; }
static u8 inc8(M *m, u8 v) { u8 r = v + 1; rF = (rF & CF) | (r & 0x80) | (r ? 0 : ZF) | ((r & 15) ? 0 : HF) | (r == 0x80 ? PF : 0); return r; }
static u8 dec8(M *m, u8 v) { u8 r = v - 1; rF = (rF & CF) | NF | (r & 0x80) | (r ? 0 : ZF) | ((v & 15) ? 0 : HF) | (r == 0x7F ? PF : 0); return r; }

static void bios(M *m) {
    u16 a = m->pc;
    switch (a) {
    case 0x0024: { int pg = m->r[H_] >> 6, sl = rA & 3; m->a8 = (m->a8 & ~(3 << 2 * pg)) | sl << 2 * pg; if (rA & 0x80 && sl == 3) m->ss3 = (m->ss3 & ~(3 << 2 * pg)) | (rA >> 2 & 3) << 2 * pg; remap(m); m->iff = 0; break; }
    case 0x0138: rA = m->a8; break;
    case 0x0180: m->iff = 0; break;
    case 0x0047: { int r = rC & 63; m->r58[r] = rB; m->ram[m->seg[3]][(r < 8 ? 0xF3DF + r : 0xFFE7 - 8 + r) & 0x3FFF] = rB; if (r == 19 || r == 23) armfh(m); break; }
    case 0x0038: m->r15 = 0; r58(m); m->iff = 1; m->eid = 1; break;
    default: break;
    }
    m->pc = pop(m); m->t += 100 * TK;
}

static void step(M *m) {
    if (m->t >= m->nref) { while (m->nref <= m->t) m->nref += 210 * TK; m->t += 25 * TK; m->lastpg = -1; }
    if (m->iff && !m->eid) {
        int i = ((m->F && (m->r58[1] & 0x20)) || (m->FH && (m->r58[0] & 0x10)) || (m->pend & m->r90[9] & 7));
        if (i) {
            m->took = 1; m->iff = 0; m->halt = 0; m->tdi = m->t; m->dipc = 0x38; m->t += 2 * TK; push(m, m->pc);
            if (m->im == 2) { u16 v = m->I << 8 | 0xFF; u8 l = rd(m, v); m->pc = l | rd(m, v + 1) << 8; } else m->pc = 0x38;
            return;
        }
    }
    int waseid = m->eid; m->eid = 0; (void)waseid;
    if (m->halt) { m->t += 4 * TK; return; }
    if (m->pc < 0x4000 && !(m->a8 & 3)) { bios(m); return; }
    m->steps++;
    u8 op = fetch(m); m->R = (m->R & 0x80) | ((m->R + 1) & 0x7F);
    u16 *ii = 0; int xd = 0;
    while (op == 0xDD || op == 0xFD) { ii = op == 0xDD ? &m->ix : &m->iy; op = fetch(m); }
    #define RDR(i) ((i) == 6 ? rd(m, HLA) : (ii && ((i) == 4 || (i) == 5)) ? ((i) == 4 ? *ii >> 8 : *ii & 255) : m->r[(i) == 7 ? A_ : (i)])
    #define HLA (ii ? (u16)(*ii + (int8_t)xd) : HL)
    #define GETD if (ii) { xd = fetch(m); m->t += TK; }
    int x = op >> 6, y = op >> 3 & 7, z = op & 7;
    if (op == 0xCB) {
        if (ii) { xd = fetch(m); u8 o = fetch(m); u16 a = *ii + (int8_t)xd; int Y = o >> 3 & 7, X = o >> 6; m->t += TK; u8 v = rd(m, a);
            if (X == 1) { rF = (rF & CF) | HF | ((v >> Y & 1) ? 0 : ZF | PF) | (Y == 7 ? v & 0x80 : 0); return; }
            v = X == 0 ? rot(m, Y, v) : X == 2 ? v & ~(1 << Y) : v | 1 << Y; m->t += 2 * TK; wr(m, a, v); if ((o & 7) != 6) m->r[(o & 7) == 7 ? A_ : (o & 7)] = v; return; }
        u8 o = fetch(m); int X = o >> 6, Y = o >> 3 & 7, Z = o & 7; u8 v = Z == 6 ? rd(m, HL) : m->r[Z == 7 ? A_ : Z];
        if (X == 1) { rF = (rF & CF) | HF | ((v >> Y & 1) ? 0 : ZF | PF) | (Y == 7 ? v & 0x80 : 0); return; }
        v = X == 0 ? rot(m, Y, v) : X == 2 ? v & ~(1 << Y) : v | 1 << Y;
        if (Z == 6) { m->t += 2 * TK; wr(m, HL, v); } else m->r[Z == 7 ? A_ : Z] = v;
        return;
    }
    if (op == 0xED) {
        op = fetch(m); x = op >> 6; y = op >> 3 & 7; z = op & 7;
        if (op == 0xC3 || op == 0xF3) { u32 v = (u32)HL * (op == 0xC3 ? BC : m->sp); SDE(v >> 16); SHL(v); rF = (rF & (HF | NF)) | (v ? 0 : ZF) | (v > 0xFFFF ? CF : 0); m->t += 34 * TK; return; }
        if ((op & 0xC7) == 0xC1) { u16 v = rA * m->r[y == 7 ? A_ : y]; SHL(v); rF = (rF & (HF | NF)) | (v ? 0 : ZF) | (v > 255 ? CF : 0); m->t += 12 * TK; return; }
        if (x == 1) switch (z) {
            case 0: m->t += 7 * TK; if ((m->t / TK) & 1) m->t += TK; { u8 v = inp(m, BC); if (y != 6) m->r[y == 7 ? A_ : y] = v; rF = (rF & CF) | szp[v]; } return;
            case 1: m->t += 7 * TK; if ((m->t / TK) & 1) m->t += TK; outp(m, BC, y == 6 ? 0 : m->r[y == 7 ? A_ : y]); return;
            case 2: { u16 h = HL, v = (y >> 1) == 0 ? BC : (y >> 1) == 1 ? DE : (y >> 1) == 2 ? HL : m->sp; int c = rF & CF; int r = y & 1 ? h + v + c : h - v - c;
                rF = (r >> 8 & 0x80) | ((r & 0xFFFF) ? 0 : ZF) | (((h ^ v ^ r) >> 8) & HF) | (y & 1 ? (((h ^ r) & (v ^ r) & 0x8000) >> 13) : (((h ^ v) & (h ^ r) & 0x8000) >> 13) | NF) | (r >> 16 & 1); SHL(r); return; }
            case 3: { u16 a = fetch16(m); int p = y >> 1; if (y & 1) { u16 v = rd(m, a); v |= rd(m, a + 1) << 8; if (p == 0) SBC_(v); else if (p == 1) SDE(v); else if (p == 2) SHL(v); else m->sp = v; }
                else { u16 v = p == 0 ? BC : p == 1 ? DE : p == 2 ? HL : m->sp; wr(m, a, v); wr(m, a + 1, v >> 8); } return; }
            case 4: { u8 v = rA; rA = 0; alu(m, 2, v); return; }
            case 5: m->pc = pop(m); m->eid = 0; return;
            case 6: m->im = y == 0 || y == 4 ? 0 : y == 2 || y == 6 ? 1 : 2; m->t += TK; return;
            case 7: switch (y) { case 0: m->I = rA; return; case 1: m->R = rA; return; case 2: case 3: rA = y == 2 ? m->I : m->R; rF = (rF & CF) | (rA & 0x80) | (rA ? 0 : ZF) | (m->iff ? PF : 0); return;
                case 4: { u8 v = rd(m, HL); m->t += 2 * TK; wr(m, HL, rA << 4 | v >> 4); rA = (rA & 0xF0) | (v & 15); rF = (rF & CF) | szp[rA]; return; }
                case 5: { u8 v = rd(m, HL); m->t += 2 * TK; wr(m, HL, v << 4 | (rA & 15)); rA = (rA & 0xF0) | v >> 4; rF = (rF & CF) | szp[rA]; return; } }
                return;
        }
        if (x == 2 && y >= 4 && z < 4) {
            int d = y & 1 ? -1 : 1, rep = y >= 6;
            if (z == 0) { u8 v = rd(m, HL); wr(m, DE, v); SHL(HL + d); SDE(DE + d); SBC_(BC - 1); rF = (rF & (SF | ZF | CF)) | (BC ? PF : 0); if (rep && BC) m->pc -= 2; return; }
            if (z == 1) { u8 v = rd(m, HL); int r = rA - v; SHL(HL + d); SBC_(BC - 1); rF = (rF & CF) | NF | (r & 0x80) | ((r & 255) ? 0 : ZF) | ((rA ^ v ^ r) & HF) | (BC ? PF : 0); if (rep && BC && !(rF & ZF)) m->pc -= 2; return; }
            if (z == 2) { m->t += 7 * TK; if ((m->t / TK) & 1) m->t += TK; u8 v = inp(m, BC); wr(m, HL, v); SHL(HL + d); rB--; rF = (rF & CF) | NF | (rB ? 0 : ZF) | (rB & 0x80); if (rep && rB) m->pc -= 2; return; }
            if (z == 3) { u8 v = rd(m, HL); m->t += 7 * TK; if ((m->t / TK) & 1) m->t += TK; rB--; outp(m, BC, v); SHL(HL + d); rF = (rF & CF) | NF | (rB ? 0 : ZF) | (rB & 0x80); if (rep && rB) m->pc -= 2; return; }
        }
        fault(m, "ED", op); return;
    }
    if (x == 0) {
        u16 h;
        switch (z) {
        case 0:
            if (y == 0) return;
            if (y == 1) { for (int i = 6; i < 8; i++) { u8 v = m->r[i]; m->r[i] = m->q[i]; m->q[i] = v; } return; }
            if (y == 2) { int8_t e = fetch(m); if (--rB) { m->pc += e; m->t += TK; } return; }
            { int8_t e = fetch(m); if (y == 3 || cond(m, y - 4)) { m->pc += e; m->t += TK; } return; }
        case 1:
            if (y & 1) { h = ii ? *ii : HL; u16 v = (y >> 1) == 0 ? BC : (y >> 1) == 1 ? DE : (y >> 1) == 2 ? h : m->sp; int r = h + v; rF = (rF & (SF | ZF | PF)) | (((h ^ v ^ r) >> 8) & HF) | (r >> 16 & 1); if (ii) *ii = r; else SHL(r); return; }
            { u16 v = fetch16(m); if (y == 0) SBC_(v); else if (y == 2) SDE(v); else if (y == 4) { if (ii) *ii = v; else SHL(v); } else m->sp = v; return; }
        case 2:
            switch (y) {
            case 0: wr(m, BC, rA); return; case 1: rA = rd(m, BC); return; case 2: wr(m, DE, rA); return; case 3: rA = rd(m, DE); return;
            case 4: { u16 a = fetch16(m); h = ii ? *ii : HL; wr(m, a, h); wr(m, a + 1, h >> 8); return; }
            case 5: { u16 a = fetch16(m); h = rd(m, a); h |= rd(m, a + 1) << 8; if (ii) *ii = h; else SHL(h); return; }
            case 6: { u16 a = fetch16(m); wr(m, a, rA); return; } case 7: { u16 a = fetch16(m); rA = rd(m, a); return; }
            }
            return;
        case 3: { int d = y & 1 ? -1 : 1; switch (y >> 1) { case 0: SBC_(BC + d); break; case 1: SDE(DE + d); break; case 2: if (ii) *ii += d; else SHL(HL + d); break; case 3: m->sp += d; } return; }
        case 4: case 5:
            if (y == 6) { GETD u16 a = HLA; u8 v = rd(m, a); v = z == 4 ? inc8(m, v) : dec8(m, v); m->t += 2 * TK; wr(m, a, v); return; }
            if (ii && (y == 4 || y == 5)) { u8 v = y == 4 ? *ii >> 8 : *ii; v = z == 4 ? inc8(m, v) : dec8(m, v); *ii = y == 4 ? (*ii & 255) | v << 8 : (*ii & 0xFF00) | v; return; }
            { int k = y == 7 ? A_ : y; m->r[k] = z == 4 ? inc8(m, m->r[k]) : dec8(m, m->r[k]); return; }
        case 6:
            if (y == 6) { if (ii) xd = fetch(m); u16 a = HLA; u8 v = fetch(m); wr(m, a, v); return; }
            { u8 v = fetch(m); if (ii && y == 4) *ii = (*ii & 255) | v << 8; else if (ii && y == 5) *ii = (*ii & 0xFF00) | v; else m->r[y == 7 ? A_ : y] = v; return; }
        case 7: {
            int a = rA, c;
            switch (y) {
            case 0: c = a >> 7; rA = a << 1 | c; rF = (rF & (SF | ZF | PF)) | c; return; case 1: c = a & 1; rA = a >> 1 | c << 7; rF = (rF & (SF | ZF | PF)) | c; return;
            case 2: c = a >> 7; rA = a << 1 | (rF & CF); rF = (rF & (SF | ZF | PF)) | c; return; case 3: c = a & 1; rA = a >> 1 | (rF & CF) << 7; rF = (rF & (SF | ZF | PF)) | c; return;
            case 4: { int f = rF, d = 0; c = f & CF; if ((f & HF) || (a & 15) > 9) d = 6; if (c || a > 0x99) { d |= 0x60; c = 1; } int r = f & NF ? a - d : a + d; rA = r; rF = szp[rA] | (f & NF) | c | ((a ^ r) & HF); return; }
            case 5: rA = ~a; rF |= HF | NF; return; case 6: rF = (rF & (SF | ZF | PF)) | CF; return; case 7: rF = (rF & (SF | ZF | PF)) | ((rF & CF) ? HF : CF); return;
            } }
        }
        return;
    }
    if (x == 1) {
        if (op == 0x76) { m->halt = 1; return; }
        if (y == 6) { GETD u16 a = HLA; wr(m, a, m->r[z == 7 ? A_ : z]); return; }
        if (z == 6) { GETD m->r[y == 7 ? A_ : y] = rd(m, HLA); return; }
        u8 v = RDR(z); if (ii && y == 4) *ii = (*ii & 255) | v << 8; else if (ii && y == 5) *ii = (*ii & 0xFF00) | v; else m->r[y == 7 ? A_ : y] = v;
        return;
    }
    if (x == 2) { if (z == 6) { GETD } alu(m, y, RDR(z)); return; }
    switch (z) {
    case 0: if (cond(m, y)) m->pc = pop(m); return;
    case 1:
        if (!(y & 1)) { u16 v = pop(m); int p = y >> 1; if (p == 0) SBC_(v); else if (p == 1) SDE(v); else if (p == 2) { if (ii) *ii = v; else SHL(v); } else { rA = v >> 8; rF = v; } return; }
        if (y == 1) { m->pc = pop(m); return; }
        if (y == 3) { for (int i = 0; i < 6; i++) { u8 v = m->r[i]; m->r[i] = m->q[i]; m->q[i] = v; } return; }
        if (y == 5) { m->pc = ii ? *ii : HL; m->t += TK; return; }
        m->sp = ii ? *ii : HL; return;
    case 2: { u16 a = fetch16(m); if (cond(m, y)) { m->pc = a; m->t += TK; } return; }
    case 3:
        switch (y) {
        case 0: m->pc = fetch16(m); m->t += TK; return;
        case 2: { u8 n = fetch(m); m->t += 7 * TK; if ((m->t / TK) & 1) m->t += TK; outp(m, rA << 8 | n, rA); return; }
        case 3: { u8 n = fetch(m); m->t += 7 * TK; if ((m->t / TK) & 1) m->t += TK; rA = inp(m, rA << 8 | n); return; }
        case 4: { u16 v = rd(m, m->sp); v |= rd(m, m->sp + 1) << 8; u16 h = ii ? *ii : HL; wr(m, m->sp + 1, h >> 8); wr(m, m->sp, h); if (ii) *ii = v; else SHL(v); return; }
        case 5: { u8 d = m->r[D_], e = m->r[E_]; m->r[D_] = m->r[H_]; m->r[E_] = m->r[L_]; m->r[H_] = d; m->r[L_] = e; return; }
        case 6: if (m->iff) { m->tdi = m->t; m->dipc = m->pc - 1; } m->iff = 0; m->t += TK; return;
        case 7: if (!m->iff) { i64 d = m->t - m->tdi; if (d > m->maxdi) { m->maxdi = d; m->maxdipc = m->dipc; } if (d > 40 * LN && m->ndil < 256) { m->dilog[m->ndil][0] = m->tdi; m->dilog[m->ndil++][1] = d << 16 | m->dipc; } m->eid = 1; } m->iff = 1; return;
        }
        return;
    case 4: { u16 a = fetch16(m); if (cond(m, y)) { push(m, m->pc); m->pc = a; } return; }
    case 5:
        if (!(y & 1)) { int p = y >> 1; m->t += TK; push(m, p == 0 ? BC : p == 1 ? DE : p == 2 ? (ii ? *ii : HL) : rA << 8 | rF); return; }
        { u16 a = fetch16(m); push(m, m->pc); m->pc = a; return; }
    case 6: alu(m, y, fetch(m)); return;
    case 7: m->t += TK; push(m, m->pc); m->pc = y * 8; return;
    }
}

/* --- the outside */
M *m_new(const u8 *rom, int opl, int ph) {
    inittab(); M *m = calloc(1, sizeof(M)); m->rom = rom; m->hasopl = opl; m->omem = calloc(1, 0x100000);
    m->fr = calloc(MAXF, sizeof(Frec)); m->ev = calloc(MAXE, sizeof(Ev)); m->snd = calloc(MAXSND, 1);
    memset(m->ff, 255, sizeof m->ff); memset(m->bios, 0xC9, sizeof m->bios); m->bios[0x2D] = 3; m->bios[0x180] = 0xC3;
    memset(m->keys, 255, 16); m->joy = 0x3F; m->seg[0] = 3; m->seg[1] = 2; m->seg[2] = 1; m->seg[3] = 0;
    m->a8 = 0xD4; m->ss3 = 0; m->bank[0] = 0; m->bank[1] = 1; m->bank[2] = 2; m->bank[3] = 3; remap(m);
    u8 *w = m->ram[0]; w[0x3CC1] = 0x80; w[0x3CC4] = 0x80; w[0x33E0] = 0x60; m->r58[1] = 0x60;
    m->z2 = -1; m->cmdk = 100; m->latline = 234; m->pc = pk(m, 0x4002) | pk(m, 0x4003) << 8; m->sp = 0xF380; m->im = 1;
    m->nvbl = 192 * LN; m->nfh = 1LL << 60; m->ln90 = ph % 262; m->nln = LN * 0 + 1; m->nref = 210 * TK; m->ver = 1;
    /* the V9990's line now: its frame begins ph lines before the V9958's */
    m->ln90 = (ph + 261) % 262; m->nln = 1; m->fr90 = 0; m->capa = m->capb = 0; m->tvdp = -10000;
    return m;
}
void m_free(M *m) { free(m->omem); free(m->fr); free(m->ev); free(m->snd); free(m); }
M *m_clone(M *s) {
    M *m = malloc(sizeof(M)); memcpy(m, s, sizeof(M)); m->omem = malloc(0x100000); memcpy(m->omem, s->omem, 0x100000);
    m->fr = malloc(MAXF * sizeof(Frec)); memcpy(m->fr, s->fr, s->nfr * sizeof(Frec)); m->ev = malloc(MAXE * sizeof(Ev)); memcpy(m->ev, s->ev, s->nev * sizeof(Ev)); m->snd = malloc(MAXSND); memcpy(m->snd, s->snd, s->nsnd); m->cap = 0; m->ln = 0; m->lg = m->lgr = 0; remap(m); return m;
}
void m_shift(M *m, int lines, int sub) { m->nln += lines * LN + sub; if (m->cact) m->ct = m->t; }             /* the V9990's frame later by so much: one longer line */
int m_run(M *m, i64 until, i64 maxs) {
    i64 s0 = m->steps;
    while (m->t < until) {
        if (m->t >= m->nln || m->t >= m->nvbl || m->t >= m->nfh) events(m);
        if (m->brk[m->pc] && !(m->skipbrk && m->brkpc == m->pc)) { m->skipbrk = 1; m->brkpc = m->pc; return 1; }
        if (m->pc == m->wpc && m->bank[2] == m->wbk && m->wn < 32768) m->wt[m->wn++] = m->t;
        i64 t0 = m->t; int at = m->pc; m->took = 0;
        step(m);
        if (m->skipbrk && at == m->brkpc && !m->took) m->skipbrk = 0;       /* (om4: an interrupt taken at a break point comes back to it: one stop, not two) */
        if (m->slow) { m->slowr += (int)(m->t - t0) * m->slow; m->t += m->slowr / 100; m->slowr %= 100; }
        if (m->nf) return 2;
        if (m->steps - s0 > maxs) return 3;
    }
    return 0;
}
void m_brk(M *m, int a, int v) { m->brk[a] = v; }
int m_peek(M *m, int a) { return pk(m, a); }
void m_poke(M *m, int a, int v) { u8 *p = m->wm[a >> 13 & 7]; if (p) p[a & 8191] = v; }
i64 m_t(M *m) { return m->t; }
int m_get(M *m, int k) { switch (k) { case 0: return m->pc; case 1: return m->sp; case 2: return m->bank[2]; case 3: return m->bank[3]; case 4: return m->nfr; case 5: return m->nev; case 6: return m->ln90; case 7: return m->fr90; case 8: return m->iff; case 9: return rA; case 10: return BC; case 11: return DE; case 12: return HL; case 13: return m->nplays; case 14: return m->nsnd; case 15: return m->ix; case 16: return m->iy; case 17: return m->a8; case 18: return m->maxdipc; case 19: return m->ndil; case 20: return m->im; case 21: return (int)((m->t - m->f58) / LN) % 262; case 22: return m->cact; } return 0; }
void m_set(M *m, int k, i64 v) { switch (k) { case 0: m->pc = v; break; case 1: m->sp = v; break; case 2: m->latline = v; break; case 3: m->cmdk = v; break; case 4: m->evall = v; break; case 5: m->joy = v; break; case 6: m->maxdi = 0; break; case 7: m->lat90 = v; break; case 8: rA = v; break; case 9: m->nfr = m->nev = 0; break; case 10: m->bank[2] = v; remap(m); break; case 11: m->bank[3] = v; remap(m); break; case 12: m->slow = v; break; case 13: m->t += v; break; case 14: out90(m, (int)(v >> 8), (u8)v); break; case 15: m->iff = v; break; case 16: m->notes[0] = 0; break; case 17: m->ndil = 0; break; case 18: SBC_((u16)v); break; case 19: SDE((u16)v); break; case 20: SHL((u16)v); break; case 21: m->wmir = v; break; case 22: m->omy = v; m->h18 = m->r90[18]; m->h22 = m->r90[22]; m->oa = m->ob = 0; m->ver++; break; } }
i64 m_get64(M *m, int k) { switch (k) { case 0: return m->maxdi; case 1: return m->steps; case 2: return m->ofh; case 3: return m->owh; case 4: return m->ofn; case 5: return m->own; } return 0; }
void m_key(M *m, int row, int bit, int down) { if (down) m->keys[row] &= ~(1 << bit); else m->keys[row] |= 1 << bit; }
void *m_ptr(M *m, int k) { switch (k) { case 0: return m->fr; case 1: return m->ev; case 2: return m->vram; case 3: return m->pal; case 4: return m->r90; case 5: return m->snd; case 6: return m->plays; case 7: return m->fault; case 8: return m->notes; case 9: return m->ram; case 10: return m->stad; case 11: return m->dilog; case 12: return m->r58; case 13: return m->psg; case 14: return m->scc; case 15: return m->oreg; case 16: return m->omem; } return 0; }
void m_cap(M *m, int a, int b, u16 *p) { m->capa = a; m->capb = b; m->cap = p; }
/* torn() on; pairs: room for 64 frames of at least `least` such lines, each from the memory of its first line and of its end; m_tornframe: their places in the record, -1 past the last */
void m_torn(M *m, int on, int least, u16 *pairs) { m->tear = on; m->tmin = least; m->tcap = pairs; m->tnc = m->nu = 0; }
int m_tornframe(M *m, int i) { return i < m->tnc ? m->tcf[i] : -1; }
/* the log on: room for n entries and for MKN rounds' sums; m_logn: how many entries, how many rounds */
void m_log(M *m, Lg *p, int n, Kn *q) { m->lg = p; m->mlg = n; m->nlg = 0; m->kn = q; m->nkn = 0; m->lgr = 0; m->knc = 0; m->opt = 0; }
int m_logn(M *m, int k) { return k ? m->nkn : m->nlg; }
void m_lines(M *m, u64 *p, int n) { m->ln = p; m->lnmax = n; m->lnn = 0; }
void m_watch(M *m, int a, int bk) { m->wpc = a; m->wbk = bk; m->wn = 0; }
int m_wn(M *m) { return m->wn; }
void *m_wt(M *m) { return m->wt; }
void m_snd0(M *m) { m->nsnd = 0; m->nplays = 0; }
void m_draw(M *m, u16 *p) { for (int y = 0; y < 212; y++) render(m, y, p + 256 * y); }
int m_size(int k) { return k == 0 ? (int)sizeof(Frec) : k == 1 ? (int)sizeof(Ev) : k == 2 ? (int)sizeof(M) : k == 3 ? (int)sizeof(Lg) : (int)sizeof(Kn); }
/* the power-on's contents: every RAM segment, the V9990's memory and palette, the OPL4's memory, from a seed; 0 leaves them 0 */
void m_fill(M *m, int seed) {
    u32 x = 0x9E3779B9u * (u32)seed | 1; u8 keep[0xC80]; memcpy(keep, m->ram[0] + 0x3380, sizeof keep);      /* (F380h-FFFFh: the BIOS has set them) */
    #define RN (x ^= x << 13, x ^= x >> 17, x ^= x << 5, (u8)(x >> 11))
    for (int s = 0; s < NSEG; s++) for (int i = 0; i < 16384; i++) m->ram[s][i] = RN;
    memcpy(m->ram[0] + 0x3380, keep, sizeof keep);
    for (int i = 0; i < 0x80000; i++) m->vram[i] = RN;
    for (int i = 0; i < 256; i++) m->pal[i] = RN & ((const u8[]){0x9F, 0x1F, 0x1F, 0})[i & 3];
    for (int i = 0; i < 0x100000; i++) m->omem[i] = RN;
    m->ver++;
}

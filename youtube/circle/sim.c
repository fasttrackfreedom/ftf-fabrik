// Circle Simulator: Physik Shorts (1080x1920) fuer den Kanal Circle.
// Aufruf: sim <modus> <seed> <param> <probe|render> <events.txt> <titel> <unter> <farbe_hex> <max>
//  modus 1 = multiply (jeder Wandkontakt erzeugt einen Ball, Klingen zerstoeren Baelle)
//  modus 2 = rings    (Ball muss aus N rotierenden Ringen mit Luecke entkommen)
//  modus 3 = grow     (Ball waechst bei jedem Abprall, bis er den Kreis fuellt)
// render: rohe BGRA Frames auf stdout, Ereignisse (zeit typ wert) in events.txt
#include <cairo.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define W 1080
#define H 1920
#define FPS 30
#define SUB 8
#define CX 540.0
#define CY 1040.0
#define R 440.0
#define MAXB 6000
#define TMAX 62.0
typedef struct { double x, y, vx, vy, r; int alive, gen; double born; } Ball;
static Ball B[MAXB]; static int NB = 0;
static unsigned long long rs = 88172645463325252ULL;
static double rnd(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (rs >> 11) * (1.0 / 9007199254740992.0); }
static FILE *EV = NULL; static double T = 0;
static void ev(int typ, double val){ if (EV) fprintf(EV, "%.4f %d %.3f\n", T, typ, val); }
static double col[3], col2[3];
static void hex(const char *h, double *c){ unsigned v; sscanf(h, "%x", &v); c[0]=((v>>16)&255)/255.0; c[1]=((v>>8)&255)/255.0; c[2]=(v&255)/255.0; }
static int addball(double x, double y, double sp, double r, int gen){
  if (NB >= MAXB) return -1; double a = rnd() * 2 * M_PI;
  B[NB] = (Ball){x, y, cos(a) * sp, sin(a) * sp, r, 1, gen, T}; return NB++;
}
// Klingen (Modus 1)
static int NBL = 2; static double blade_w = 0.16, omega = 0.9, bang = 0, BL = 0.36;
static double angdiff(double a, double b){ double d = fmod(a - b, 2*M_PI); if (d < -M_PI) d += 2*M_PI; if (d > M_PI) d -= 2*M_PI; return d; }
// Ringe (Modus 2)
#define MAXR 40
static int NR = 12, ring_alive[MAXR]; static double ring_r[MAXR], ring_rot[MAXR], ring_w[MAXR], gap = 0.55; static int cur = 0;
static double shards[4000][6]; static int NS = 0; // x y vx vy life hue
static void shatter(double rr){ for (int k = 0; k < 90 && NS < 4000; k++){ double a = rnd()*2*M_PI, s = 2 + rnd()*6;
  shards[NS][0]=CX+cos(a)*rr; shards[NS][1]=CY+sin(a)*rr; shards[NS][2]=cos(a)*s+(rnd()-.5)*3; shards[NS][3]=sin(a)*s+(rnd()-.5)*3; shards[NS][4]=1; shards[NS][5]=rnd(); NS++; } }
static int mode, MAXC; static double param; static int counter = 0, done = 0; static double done_t = -1, flash = 0;
static double grav = 0;

static void step(double dt){
  if (mode == 1){
    bang += omega * dt;
    for (int i = 0; i < NB; i++){ Ball *b = &B[i]; if (!b->alive) continue;
      b->x += b->vx * dt; b->y += b->vy * dt;
      double dx = b->x - CX, dy = b->y - CY, d = sqrt(dx*dx + dy*dy);
      if (d + b->r > R){ double nx = dx/d, ny = dy/d, vn = b->vx*nx + b->vy*ny;
        if (vn > 0){ b->vx -= 2*vn*nx; b->vy -= 2*vn*ny; b->x = CX + nx*(R-b->r); b->y = CY + ny*(R-b->r);
          if (rnd() < param && counter < MAXC){ int j = addball(b->x - nx*b->r*2.2, b->y - ny*b->r*2.2, 360 + rnd()*160, b->r, b->gen+1);
              if (j >= 0){ double a = atan2(-ny, -nx) + (rnd()-.5)*2.2; B[j].vx = cos(a)*(360+rnd()*160); B[j].vy = sin(a)*(360+rnd()*160); } ev(1, (double)NB); } } }
      if (T > 4.0 && d > R*(1-BL)){ double a = atan2(dy, dx);
        for (int k = 0; k < NBL; k++){ double ba = bang + k * 2*M_PI/NBL; double half = blade_w * ((d - R*(1-BL))/(R*BL)) * 0.5;
          if (fabs(angdiff(a, ba)) < half + b->r/d){ b->alive = 0; ev(2, 0); break; } } }
    }
    int c = 0; for (int i = 0; i < NB; i++) c += B[i].alive; counter = c;
    if (c == 0 && !done){ done = 1; done_t = T; ev(4, 0); }
    if (c >= MAXC && !done){ done = 1; done_t = T; flash = 1; ev(3, 0); }
    // tote Baelle verdichten
    if (NB > MAXB - 50){ int j = 0; for (int i = 0; i < NB; i++) if (B[i].alive) B[j++] = B[i]; NB = j; }
  } else if (mode == 2){
    for (int k = 0; k < NR; k++) ring_rot[k] += ring_w[k] * dt;
    Ball *b = &B[0]; b->vy += grav * dt; b->x += b->vx*dt; b->y += b->vy*dt;
    double dx = b->x - CX, dy = b->y - CY, d = sqrt(dx*dx + dy*dy);
    if (cur < NR){ double rr = ring_r[cur];
      if (d + b->r > rr){ double a = atan2(dy, dx); double g0 = ring_rot[cur];
        if (fabs(angdiff(a, g0)) < gap/2 - b->r/rr*0.5){ ring_alive[cur] = 0; shatter(rr); counter++; ev(3, counter); cur++; flash = 0.6;
          double sp = sqrt(b->vx*b->vx + b->vy*b->vy); if (sp < 900){ b->vx *= 1.04; b->vy *= 1.04; } }
        else { double nx = dx/d, ny = dy/d, vn = b->vx*nx + b->vy*ny;
          if (vn > 0){ b->vx -= 2*vn*nx; b->vy -= 2*vn*ny; b->x = CX + nx*(rr-b->r); b->y = CY + ny*(rr-b->r);
            double tx = -ny, ty = nx; double kick = (rnd()-.5)*90; b->vx += tx*kick; b->vy += ty*kick; ev(1, cur); } } } }
    else if (!done){ done = 1; done_t = T; ev(4, 0); }
    for (int s = 0; s < NS; s++){ shards[s][0]+=shards[s][2]*dt*60; shards[s][1]+=shards[s][3]*dt*60; shards[s][4]-=dt*0.9; }
  } else {
    Ball *b = &B[0]; b->vy += grav*dt; b->x += b->vx*dt; b->y += b->vy*dt;
    double dx = b->x - CX, dy = b->y - CY, d = sqrt(dx*dx + dy*dy);
    if (d + b->r > R){ double nx = dx/d, ny = dy/d, vn = b->vx*nx + b->vy*ny;
      if (vn > 0){ b->vx -= 2*vn*nx; b->vy -= 2*vn*ny; double tx = -ny, ty = nx; double kick=(rnd()-.5)*60; b->vx+=tx*kick; b->vy+=ty*kick;
        double sp = sqrt(b->vx*b->vx+b->vy*b->vy); if (sp < 700){ b->vx *= 700/sp; b->vy *= 700/sp; }
        if (!done){ b->r += param; counter++; ev(1, b->r); } b->x = CX + nx*(R-b->r); b->y = CY + ny*(R-b->r); } }
    if (b->r >= R - 4 && !done){ b->r = R - 4; b->x = CX; b->y = CY; b->vx = b->vy = 0; done = 1; done_t = T; flash = 1; ev(3, counter); }
  }
}
static void text(cairo_t *c, const char *s, double size, double y, double r, double g, double bl, double a){
  cairo_select_font_face(c, "Poppins", CAIRO_FONT_SLANT_NORMAL, CAIRO_FONT_WEIGHT_BOLD); cairo_set_font_size(c, size);
  cairo_text_extents_t e; cairo_text_extents(c, s, &e); cairo_move_to(c, W/2 - e.width/2 - e.x_bearing, y); cairo_set_source_rgba(c, r, g, bl, a); cairo_show_text(c, s); cairo_new_path(c);
}
static void fmtnum(char *o, int v){ if (v >= 1000) sprintf(o, "%d,%03d", v/1000, v%1000); else sprintf(o, "%d", v); }
static void draw(cairo_t *c, const char *title, const char *sub){
  cairo_new_path(c); cairo_set_source_rgb(c, 0.02, 0.025, 0.04); cairo_paint(c);
  double gl = 0.55 + 0.45*fmin(1, flash);
  // Arena
  if (mode != 2){ cairo_set_line_width(c, 14); cairo_set_source_rgba(c, col[0], col[1], col[2], 0.10*gl); cairo_new_sub_path(c); cairo_arc(c, CX, CY, R+6, 0, 2*M_PI); cairo_stroke(c);
    cairo_set_line_width(c, 4); cairo_set_source_rgba(c, 1, 1, 1, 0.85); cairo_new_sub_path(c); cairo_arc(c, CX, CY, R+2, 0, 2*M_PI); cairo_stroke(c); }
  if (mode == 1){
    for (int k = 0; k < NBL; k++){ double ba = bang + k*2*M_PI/NBL; double half = blade_w*0.5;
      double r0 = R*(1-BL);
      cairo_move_to(c, CX + cos(ba)*r0, CY + sin(ba)*r0);
      cairo_line_to(c, CX + cos(ba-half)*R, CY + sin(ba-half)*R); cairo_line_to(c, CX + cos(ba+half)*R, CY + sin(ba+half)*R); cairo_close_path(c);
      cairo_pattern_t *p = cairo_pattern_create_linear(CX+cos(ba)*r0, CY+sin(ba)*r0, CX+cos(ba)*R, CY+sin(ba)*R);
      cairo_pattern_add_color_stop_rgba(p, 0, 0.5, 0.52, 0.58, 0.9); cairo_pattern_add_color_stop_rgba(p, 1, 0.97, 0.98, 1, 1);
      cairo_set_source(c, p); cairo_fill(c); cairo_pattern_destroy(p); }
  }
  if (mode == 2){
    for (int k = NR-1; k >= 0; k--){ if (!ring_alive[k]) continue; double rr = ring_r[k], g0 = ring_rot[k];
      double h = (double)k/NR; double rc = col[0]*(1-h)+col2[0]*h, gc = col[1]*(1-h)+col2[1]*h, bc = col[2]*(1-h)+col2[2]*h;
      cairo_set_line_cap(c, CAIRO_LINE_CAP_ROUND);
      cairo_set_line_width(c, 16); cairo_set_source_rgba(c, rc, gc, bc, k==cur?0.35:0.12); cairo_new_sub_path(c); cairo_arc(c, CX, CY, rr, g0+gap/2, g0-gap/2+2*M_PI); cairo_stroke(c);
      cairo_set_line_width(c, 6); cairo_set_source_rgba(c, rc, gc, bc, k==cur?1:0.75); cairo_new_sub_path(c); cairo_arc(c, CX, CY, rr, g0+gap/2, g0-gap/2+2*M_PI); cairo_stroke(c); }
    for (int s = 0; s < NS; s++){ if (shards[s][4] <= 0) continue; double h = shards[s][5];
      cairo_set_source_rgba(c, col[0]*(1-h)+col2[0]*h, col[1]*(1-h)+col2[1]*h, col[2]*(1-h)+col2[2]*h, shards[s][4]); cairo_new_sub_path(c); cairo_arc(c, shards[s][0], shards[s][1], 4, 0, 2*M_PI); cairo_fill(c); }
  }
  // Baelle
  for (int i = 0; i < NB; i++){ Ball *b = &B[i]; if (!b->alive) continue;
    double h = mode == 1 ? fmin(1, b->gen/14.0) : 0; double rc = col[0]*(1-h)+col2[0]*h, gc = col[1]*(1-h)+col2[1]*h, bc = col[2]*(1-h)+col2[2]*h;
    double age = T - b->born; double s = age < 0.15 ? age/0.15 : 1;
    double gr = mode == 1 ? b->r*2.1 : fmin(b->r*2.1, b->r + 22);
    if (mode == 3){ cairo_save(c); cairo_new_sub_path(c); cairo_arc(c, CX, CY, R, 0, 2*M_PI); cairo_clip(c); }
    if (NB < 1500 || mode != 1){ cairo_new_path(c); cairo_set_source_rgba(c, rc, gc, bc, 0.22); cairo_new_sub_path(c); cairo_arc(c, b->x, b->y, gr*s, 0, 2*M_PI); cairo_fill(c); }
    if (mode == 3) cairo_restore(c);
    cairo_set_source_rgb(c, rc, gc, bc); cairo_new_sub_path(c); cairo_arc(c, b->x, b->y, b->r*s, 0, 2*M_PI); cairo_fill(c);
    if (mode != 1){ cairo_set_source_rgba(c, 1, 1, 1, 0.55); cairo_new_sub_path(c); cairo_arc(c, b->x - b->r*0.3, b->y - b->r*0.3, b->r*0.35, 0, 2*M_PI); cairo_fill(c); } }
  // Texte
  char num[32], mx[48]; fmtnum(num, counter);
  text(c, title, 50, 250, 1, 1, 1, 0.95);
  if (sub[0]) text(c, sub, 34, 310, col[0], col[1], col[2], 0.95);
  text(c, num, 150, 500, 1, 1, 1, 1);
  if (mode == 1){ char m[32]; fmtnum(m, MAXC); sprintf(mx, "MAX %s", m); }
  else if (mode == 2) sprintf(mx, "OF %d RINGS", NR); else sprintf(mx, "BOUNCES");
  text(c, mx, 30, 552, 0.7, 0.72, 0.8, 0.9);
  if (done){ double k = fmin(1, (T - done_t)/0.4);
    const char *m = (mode == 1 && counter == 0) ? "ALL GONE" : (mode == 2 ? "ESCAPED!" : (mode == 1 ? "FULL!" : "FILLED!"));
    text(c, m, 110, 1640, col2[0], col2[1], col2[2], k);
    double k2 = fmin(1, fmax(0, (T - done_t - 0.8)/0.5));
    text(c, "This channel runs 100% on AI", 40, 1745, 1, 1, 1, k2*0.95);
    text(c, "Your own AI channel? Link in bio", 40, 1800, col[0], col[1], col[2], k2); }
  if (flash > 0){ cairo_set_source_rgba(c, 1, 1, 1, flash*0.08); cairo_paint(c); }
}
int main(int argc, char **argv){
  if (argc < 10){ fprintf(stderr, "args\n"); return 1; }
  mode = atoi(argv[1]); rs ^= strtoull(argv[2], 0, 10) * 2654435761ULL + 1; for (int i = 0; i < 20; i++) rnd();
  param = atof(argv[3]); int render = !strcmp(argv[4], "render"); EV = fopen(argv[5], "w");
  hex(argv[8], col); MAXC = atoi(argv[9]);
  col2[0] = 1 - col[0]*0.3; col2[1] = 0.95; col2[2] = 0.35 + col[2]*0.4; if (argc > 10) hex(argv[10], col2);
  if (mode == 1){ NBL = 2 + (int)(rnd()*2); omega = (0.7 + rnd()*0.6) * (rnd() < .5 ? -1 : 1); blade_w = 0.13 + rnd()*0.06; addball(CX + 120, CY - 60, 560, 9, 0); }
  if (mode == 2){ NR = MAXC; for (int k = 0; k < NR; k++){ ring_r[k] = 70 + k * (R - 70) / (NR - 1); ring_alive[k] = 1; ring_rot[k] = rnd()*2*M_PI; ring_w[k] = (0.6 + rnd()*0.9) * (k % 2 ? 1 : -1); }
    grav = 380; addball(CX, CY, 420, 13, 0); gap = param > 0 ? param : 0.8; }
  if (mode == 3){ grav = 900; addball(CX + 40, CY - 200, 500, 14, 0); }
  cairo_surface_t *sf = render ? cairo_image_surface_create(CAIRO_FORMAT_RGB24, W, H) : NULL; cairo_t *c = render ? cairo_create(sf) : NULL;
  if (c) cairo_set_antialias(c, CAIRO_ANTIALIAS_GOOD);
  int frames = (int)(TMAX * FPS);
  for (int f = 0; f < frames; f++){
    for (int s = 0; s < SUB; s++){ step(1.0/FPS/SUB); T += 1.0/FPS/SUB; }
    flash *= 0.9;
    if (render){ draw(c, argv[6], argv[7]); cairo_surface_flush(sf); fwrite(cairo_image_surface_get_data(sf), 1, W*H*4, stdout); }
    if (done && T - done_t > 4.2) break;
  }
  fprintf(stderr, "ende %.2f done %d zaehler %d\n", T, done, counter);
  if (EV) fclose(EV); return 0;
}

// Independent filter harness (Claude review, 2026-12-06).
// Reads VF queries (hex-float text) and runs Tight Inclusion's public vertexFaceCCD
// with several numerical-error filters. Writes one CSV row per (query, filter).
//
// Input line format (whitespace separated):
//   id  24 x hexfloat (v_t0 f0_t0 f1_t0 f2_t0 v_t1 f0_t1 f1_t1 f2_t1, xyz each)
//   tstar(hexfloat, exact earliest root; inf if none)  dist_tol(hexfloat)  M_scene(hexfloat)
//
// Filters (per axis k, M_k = max |coord_k| over the 8 query points):
//   auto      : err = {-1,-1,-1}  -> library computes 60u*min(M_k,1)^3
//   paper     : 60u*max(M_k,1)^3                        (Wang et al. 2021 Eq. 5 as reported)
//   paperS    : 60u*max(M_scene,1)^3                    (scene-level M, same for all axes)
//   lin50     : 50u*M_k + 2^-1000                        (experimental)
//   lin64     : 64u*M_k + 2^-1000                        (experimental)
//   zero      : 0                                       (negative control: no filter)
#include <tight_inclusion/ccd.hpp>
#include <tight_inclusion/interval_root_finder.hpp>
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <algorithm>

using namespace ticcd;

int main(int argc, char **argv)
{
    if (argc < 2) {
        std::fprintf(stderr, "usage: %s queries.txt [max_itr]\n", argv[0]);
        return 2;
    }
    long max_itr = argc > 2 ? std::atol(argv[2]) : 1000000;
    FILE *f = std::fopen(argv[1], "r");
    if (!f) { std::perror("open"); return 2; }
    const double u = std::ldexp(1.0, -53);
    const double C_VF = 6.661338147750939e-15; // == 60u
    if (C_VF != 60 * u) { std::fprintf(stderr, "constant mismatch\n"); return 3; }
    const double eta = std::ldexp(1.0, -1000);
    const char *names[] = {"auto", "paper", "paperS", "lin50", "lin64", "zero"};
    std::printf("id,filter,hit,toi,tstar,miss,late,lead,toi_zero,eps_x,eps_y,eps_z\n");
    char idbuf[256];
    while (std::fscanf(f, "%255s", idbuf) == 1) {
        double c[24], tstar, dtol, Ms;
        for (int i = 0; i < 24; i++)
            if (std::fscanf(f, "%la", &c[i]) != 1) return 4;
        if (std::fscanf(f, "%la %la %la", &tstar, &dtol, &Ms) != 3) return 4;
        Vector3 P[8];
        for (int j = 0; j < 8; j++) P[j] = Vector3(c[3 * j], c[3 * j + 1], c[3 * j + 2]);
        double M[3] = {0, 0, 0};
        for (int j = 0; j < 8; j++)
            for (int k = 0; k < 3; k++) M[k] = std::max(M[k], std::fabs(P[j][k]));
        for (int fi = 0; fi < 6; fi++) {
            Array3 err;
            for (int k = 0; k < 3; k++) {
                switch (fi) {
                case 0: err[k] = -1; break;
                case 1: { double m = std::max(M[k], 1.0); err[k] = C_VF * m * m * m; } break;
                case 2: { double m = std::max(Ms, 1.0); err[k] = C_VF * m * m * m; } break;
                case 3: err[k] = 50 * u * M[k] + eta; break;
                case 4: err[k] = 64 * u * M[k] + eta; break;
                case 5: err[k] = 0; break;
                }
            }
            Array3 shown = err;
            if (fi == 0) {
                std::vector<Vector3> vl(P, P + 8);
                shown = get_numerical_error(vl, true, false);
            }
            double toi = INFINITY, otol = 0;
            bool hit = vertexFaceCCD(
                P[0], P[1], P[2], P[3], P[4], P[5], P[6], P[7], err, 0.0, toi,
                dtol, 1.0, max_itr, otol);
            bool has_root = std::isfinite(tstar);
            int miss = has_root && !hit;
            int late = hit && has_root && toi > tstar;
            double lead = (hit && has_root) ? tstar - toi : NAN;
            std::printf("%s,%s,%d,%.17g,%.17g,%d,%d,%.17g,%d,%.6a,%.6a,%.6a\n", idbuf,
                        names[fi], (int)hit, toi, tstar, miss, late, lead,
                        (int)(hit && toi == 0), shown[0], shown[1], shown[2]);
        }
    }
    return 0;
}

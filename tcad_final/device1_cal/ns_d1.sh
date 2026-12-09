#!/bin/sh
# ns_d1.sh - peak electron density and sheet density (+-60 nm around the peak) from a cut CSV (X um, eDensity cm^-3, ...).
for f in "$@"; do
  awk -F, -v f="$f" '
    NR > 1 && $1 + 0 == $1 { n++; x[n] = $1; e[n] = $2 }
    END {
      p = 1; for (i = 1; i <= n; i++) if (e[i] > e[p]) p = i
      s = 0; for (i = 2; i <= n; i++) if (x[i] > x[p] - 0.06 && x[i] < x[p] + 0.06 && x[i-1] > x[p] - 0.06 && x[i-1] < x[p] + 0.06)
        s += 0.5 * (e[i] + e[i-1]) * (x[i] - x[i-1])
      if (s < 0) s = -s
      printf "%s: %d points, peak %.3e cm^-3 at X = %.4f um, n_s = %.4e cm^-2\n", f, n, e[p], x[p], s * 1e-4
    }' "$f"
done

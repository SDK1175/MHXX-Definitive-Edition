/* MHXX build: GU main offsets known only at run time (MAIN(v) of a variable, a GU offset a data file carries) ->
 * MHXX's, by every row of tools/gu2xx.tsv (xx.h). A constant is turned at compile time (xx.h XX). */
#define XX_TABLE
#include "xx.h"

uint32_t xx_rt(uint32_t gu) {
    uint32_t lo = 0, hi = XX_ROWS;
    while (lo < hi) {   /* the last row starting at or below gu */
        uint32_t mid = (lo + hi) / 2;
        if (xx_rows[mid][0] <= gu) lo = mid + 1;
        else hi = mid;
    }
    if (lo && gu - xx_rows[lo - 1][0] < xx_rows[lo - 1][1]) return gu - xx_rows[lo - 1][0] + xx_rows[lo - 1][2];
    return 0;
}

/* em002_01.c: Azure Rathalos (GU Rathalos variant 1, ID 0x102): his own shell families.
 * C = confirmed in code, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4.
 *
 * GU runs him in the Rath class uEm001_00 with Rathian, Rathalos and Pink Rathian. The hooks he shares with Pink
 * Rathian are one handler each in monsters/4u/pink_rathian/module/em001_01.c (the porting guide: a hook site's second user
 * turns its handler into a shared dispatcher): the shell preload (slot 86 d0ca90 gives variant 1 no family; the
 * handler gives him Rathalos' 87 / 93 / none, variant 0's branch), 4U's partner map at slot 129's seven partner calls
 * (Azure <-> Pink, GU's default Rathalos otherwise) and the action / motion log at slot 125 (prefix "arport:").
 *
 * His own here: the swap of his shell families (core module/shellswap.c, struct shellswap). GU caches one def per
 * shell id for every monster (0x48c388), and a GU Rathalos can share his quests (4U m10613), so Rathalos' families 87 /
 * 93 stay GU's. Every request of 87 / 93 whose owner is he takes his copy (found by file ID: AR_SHELL00_FILE /
 * AR_SHELL01_FILE, tools/build_em002_01_arc.py asserts them), whoever posts it (his class's posts and their shells'
 * children). His copies are GU Rathalos' families plus the kinds GU's class posts for variant 1 that Rathalos' lack
 * (tools/shots_em002_01.py, C): family 00 kind 37 (7/112 d0e97c: 4U's uShell001 kind 0 for em 4, GU's kind 0 under
 * slot 37) and family 01 kinds 41 / 42 / 43 (the G-rank bursts of 7/17 / 7/78, d0d990: 4U uShell003 205, GU Silver's
 * hit data). Without them those requests found no kind in Rathalos' def (S: refused). A GU Rathalos next to him keeps
 * GU's families. Multiplayer: every machine runs GU's handlers and posts its own shells; the swap is local and lasts
 * one request. All addresses through MAIN / FN (module/shellswap.c). Log: "mhgu-de: shell swap ar" (shellswap.c). */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "shellswap.h"

#define AR_FAM00_ID     87u         /* GU shell table row em002_00_shell00 (slot 86 d0cb0c, variant 0 of em 2) */
#define AR_FAM01_ID     93u         /* em002_00_shell01 */
#define AR_SHELL00_FILE PORT_FID(0x10e0cu)    /* his em002_01_shell00 def (the arc builder's EXTRA_ORDER 'shell00') */
#define AR_SHELL01_FILE PORT_FID(0x10e0du)    /* his em002_01_shell01 def ('shell01') */

static uint32_t ar_fid(uint32_t id)
{
    return id == AR_FAM00_ID ? AR_SHELL00_FILE : id == AR_FAM01_ID ? AR_SHELL01_FILE : 0;
}

static int ar_any(uint32_t id) { return id == AR_FAM00_ID || id == AR_FAM01_ID; }

const struct shellswap em002_01_shellswap = { AZURE_RATHALOS_EM_ID, "ar", ar_fid, ar_any };

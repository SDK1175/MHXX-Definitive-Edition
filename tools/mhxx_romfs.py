"""mhxx_romfs.py : the mod's quests where MHXX looks for them, in an installed mod's romfs folder.

  python3 tools/mhxx_romfs.py ROMFS      ROMFS = the mod's romfs folder (MHXX Recomp: build/mods/<mod>/romfs)

GU keeps loose quests in nativeNX/loc/quest/questData/questData_%07d.ext and their text in nativeNX/<lang>/quest/
questData/questData_%07d_<lang>.gmd; MHXX in nativeNX/quest/questData/ for both, its text as _jpn (MHXX main 0x155856f
"quest\\questData\\questData_%07d", 0x1546d6e "..._%07d_%s"; MHXX's tables are *_jpn.gmd). Copies each quest and its
English text there (the mod's own text, as English: no GU text is touched). The release's files stay as they are.
"""
import os, shutil, sys


def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    nx = os.path.join(sys.argv[1], 'nativeNX')
    src_q, src_t = os.path.join(nx, 'loc', 'quest', 'questData'), os.path.join(nx, 'eng', 'quest', 'questData')
    if not os.path.isdir(src_q): sys.exit('%s: no loc/quest/questData (not the mod\'s romfs folder?)' % nx)
    dst = os.path.join(nx, 'quest', 'questData')
    os.makedirs(dst, exist_ok=True)
    nq = nt = 0
    for f in sorted(os.listdir(src_q)):
        if f.startswith('questData_') and f.endswith('.ext'):
            shutil.copyfile(os.path.join(src_q, f), os.path.join(dst, f))
            nq += 1
    for f in sorted(os.listdir(src_t)) if os.path.isdir(src_t) else []:
        if f.startswith('questData_') and f.endswith('_eng.gmd'):
            shutil.copyfile(os.path.join(src_t, f), os.path.join(dst, f[:-len('_eng.gmd')] + '_jpn.gmd'))
            nt += 1
    print('%d quest(s) and %d text file(s) into %s' % (nq, nt, dst))


if __name__ == '__main__':
    main()

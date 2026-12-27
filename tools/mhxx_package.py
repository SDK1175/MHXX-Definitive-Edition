"""mhxx_package.py : the MHXX Recomp release of the mod, made from a GU release and this fork's MHXX module build.

  python3 tools/mhxx_package.py RELEASE OUT      RELEASE = an extracted GU release's 'MHGU Definitive Edition' folder
                                                 (exefs/, romfs/, mod.json); OUT = the folder the result goes in

The result is OUT/MHXX-DE/ (a mod folder for MHXX Recomp's build/mods/) and OUT/MHXX-DE-<version>.zip holding it:
RELEASE's files, its exefs replaced by module/out's MHXX build (subsdk1 and MHXX's IPS, 9D4C86E6EF74504AFA3A485C9797653B:
module/build.py), and its romfs given the quest and map files the way MHXX keeps them (tools/mhxx_romfs.py), so a
player only extracts the zip; GU's own files stay beside them as the tested installs had them. <version> is
RELEASE's mod.json version.
"""
import json, os, shutil, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NAME = 'MHXX-DE'
EXEFS = ('subsdk1', '9D4C86E6EF74504AFA3A485C9797653B.ips')      # module/build.py's MHXX outputs


def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    rel, out = sys.argv[1], sys.argv[2]
    for p in ('exefs', 'romfs', 'mod.json'):
        if not os.path.exists(os.path.join(rel, p)):
            sys.exit('%s: no %s (not an extracted GU release\'s mod folder?)' % (rel, p))
    built = [os.path.join(ROOT, 'module', 'out', f) for f in EXEFS]
    for p in built:
        if not os.path.isfile(p): sys.exit('%s: missing (run python3 module/build.py first)' % p)
    version = json.load(open(os.path.join(rel, 'mod.json'), encoding='utf-8')).get('version')
    if not version: sys.exit('%s: no version' % os.path.join(rel, 'mod.json'))

    dst = os.path.join(out, NAME)
    if os.path.exists(dst): sys.exit('%s: already there (remove it first)' % dst)
    shutil.copytree(rel, dst)
    shutil.rmtree(os.path.join(dst, 'exefs'))          # GU's subsdk1 and GU build's IPS
    os.makedirs(os.path.join(dst, 'exefs'))
    for p in built: shutil.copyfile(p, os.path.join(dst, 'exefs', os.path.basename(p)))
    subprocess.run([sys.executable, os.path.join(HERE, 'mhxx_romfs.py'), os.path.join(dst, 'romfs')], check=True)

    z = os.path.join(out, '%s-%s.zip' % (NAME, version))
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
        for d, _, files in os.walk(dst):
            for n in sorted(files):
                p = os.path.join(d, n)
                f.write(p, os.path.relpath(p, out))
    print('%s and %s' % (dst, z))


if __name__ == '__main__':
    main()

# usage: applyicons.py fitlog.txt [fraction]  -> nudges icon placements in index.html by the fitted moves
import sys, re
R='/Users/lekan/Dev/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
FR = float(sys.argv[2]) if len(sys.argv) > 2 else 0.75
MIN_GAIN = 0.5
fits = {}
for line in open(sys.argv[1]):
    m = re.match(r'(\S+)\s+centre \(\s*([\d.]+),\s*([\d.]+)\) mae\s+([\d.]+) ->\s+([\d.]+)\s+move dx ([+-][\d.]+) dy ([+-][\d.]+) scale ([\d.]+)', line)
    if m:
        n = m.group(1); v = list(map(float, m.groups()[1:]))
        fits[n] = dict(cx=v[0], cy=v[1], gain=v[2]-v[3], dx=v[4], dy=v[5], s=v[6])
# name -> (regex matching the element's line, default w, h, uses --dy instead of --cy)
MAP = {
 'bird': (r'href="#i-bird"', 42, 32, False), 'home': (r'href="#i-home"', 28, 28, False),
 'search': (r'aria-label="Explore"', 28, 28, False), 'bell': (r'aria-label="Notifications"', 28, 28, False),
 'mail': (r'aria-label="Messages"', 28, 28, False), 'explore': (r'aria-label="Discover"', 28, 28, False),
 'bookmark': (r'aria-label="Bookmarks"', 28, 28, False), 'lists': (r'aria-label="Lists"', 28, 28, False),
 'people': (r'aria-label="Communities"', 28, 28, False), 'x': (r'aria-label="Premium"', 28, 28, False),
 'profile': (r'aria-label="Profile"', 28, 28, False), 'more': (r'aria-label="More" href=|href="#" aria-label="More"', 28, 28, False),
 'feather': (r'href="#i-feather"', 32, 30, False), 'gear': (r'href="#i-gear"', 24, 24, False),
 'pillsearch': (r'href="#i-search-thin"', 24, 24, False),
 'image': (r'aria-label="Media"', 24, 24, False), 'square': (r'aria-label="GIF"', 24, 24, False),
 'poll': (r'aria-label="Poll"', 24, 24, False), 'smile': (r'aria-label="Emoji"', 24, 24, False),
 'schedule': (r'aria-label="Schedule"', 24, 24, False), 'pin': (r'aria-label="Location"', 24, 24, False),
 'globe': (r'href="#i-globe"', 19, 19, False), 'chev': (r'--cx:952;.*href="#i-chevron"', 19, 19, False),
 'showmore': (r'--cx:1421.6;.*href="#i-chevron"|--cx:142[01][.\d]*;--cy:79[\d.]*;.*href="#i-chevron"', 17, 17, False),
 'reply': (r'aria-label="Reply"', 24, 22, True), 'rt': (r'aria-label="Repost"', 24, 20, True),
 'like': (r'aria-label="Like"', 24, 24, True), 'stats': (r'aria-label="Views"', 24, 20, True),
 'share': (r'aria-label="Share"', 22, 22, True),
 'dotsF': (r'class="ic dots".*--cx:105[0-9.]*;', 18.1, 4.1, False), 'dotsT': (r'class="ic dots".*--cx:142[0-9.]*;', 18.1, 4.1, False),
 'acctdots': (r'acct-dots', 25.6, 5.2, False),
}
# merge row fits
def merged(keys):
    ks = [k for k in keys if k in fits]
    if not ks: return None
    f = {k: sum(fits[x][k] for x in ks)/len(ks) for k in ('dx','dy','s','gain','cx','cy')}
    return f
fits['reply'] = merged(['reply1','reply3']); fits['rt'] = merged(['rt1','rt3']); fits['like'] = merged(['like1'])
fits['stats'] = merged(['stats1','stats3']); fits['share'] = merged(['share1'])
fits['dotsF'] = merged(['dotsF1']); fits['dotsT'] = merged(['dotsT1'])
lines = open(R+'index.html').read().split('\n')
for name, (pat, dw, dh, rowdy) in MAP.items():
    f = fits.get(name)
    if not f or f['gain'] < MIN_GAIN: continue
    hits = [i for i, l in enumerate(lines) if re.search(pat, l) and 'style="' in l and '--cx' in l]
    for i in hits:
        l = lines[i]
        st = re.search(r'style="([^"]*)"', l).group(1)
        props = dict(p.split(':', 1) for p in st.split(';') if ':' in p)
        cx = float(props['--cx']); w = float(props.get('--w', dw)); h = float(props.get('--h', dh))
        s = 1 + (f['s'] - 1)*FR; dx = f['dx']*FR; dy = f['dy']*FR
        # scale about the ink centre of the fitted instance; other copies (dots) keep their own centre
        own = abs(float(props.get("--cy", f["cy"])) - f["cy"]) > 6
        ncx = f['cx'] + s*(cx - f['cx']) + dx
        props['--cx'] = f'{ncx:.2f}'.rstrip('0').rstrip('.')
        if rowdy:
            props['--dy'] = f'{float(props.get("--dy", 0)) + dy:.2f}'.rstrip('0').rstrip('.')
        else:
            cy = float(props['--cy']); ncy = (cy + dy) if own else (f['cy'] + s*(cy - f['cy']) + dy)
            props['--cy'] = f'{ncy:.2f}'.rstrip('0').rstrip('.')
        if abs(s - 1) > 0.004:
            props['--w'] = f'{w*s:.2f}'.rstrip('0').rstrip('.'); props['--h'] = f'{h*s:.2f}'.rstrip('0').rstrip('.')
        nst = ';'.join(f'{k}:{v}' for k, v in props.items())
        lines[i] = l.replace(f'style="{st}"', f'style="{nst}"')
        print(name, '|', st, '->', nst)
open(R+'index.html', 'w').write('\n'.join(lines))

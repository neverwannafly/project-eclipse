"""Debug plan plot of the left half."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from layout import make_layout
lay = make_layout()
fig, ax = plt.subplots(figsize=(16, 11))
def draw(p, **kw):
    geoms = getattr(p, 'geoms', [p])
    for q in geoms:
        x, y = q.exterior.xy; ax.plot(x, y, **kw)
        for i in q.interiors:
            x, y = i.xy; ax.plot(x, y, **kw)
draw(lay['case_outer'], color='k'); draw(lay['inner'], color='gray')
draw(lay['pcb'], color='g', lw=0.6)
draw(lay['plate_with_tabs'], color='b')
for c in lay['caps']: draw(c, color='orange', lw=0.6)
draw(lay['tower_zone'], color='purple'); draw(lay['tower_void'], color='purple', ls='--')
for t in lay['tab_pockets']: draw(t, color='c', lw=0.6)
for s in lay['screws']: ax.plot(*s, 'ro')
draw(lay['usb_slot'].intersection(lay['case_outer']), color='r')
draw(lay['psw_pocket'], color='m'); draw(lay['psw_slot'], color='m')
draw(lay['batt'], color='brown')
draw(lay['oled_win'], color='k'); draw(lay['oled_cover'], color='k', ls=':')
draw(lay['reset_hole'], color='k')
for f in lay['feet']: ax.add_patch(plt.Circle(f, 5.25, fill=False, color='gray'))
c = lay['g']['controller_left']
ax.add_patch(plt.Rectangle((c['x']-c['w']/2, c['y']-c['h']/2), c['w'], c['h'], fill=False, color='teal'))
ax.set_aspect('equal'); ax.invert_yaxis(); ax.grid(lw=0.2)
plt.savefig(sys.argv[1], dpi=90, bbox_inches='tight')

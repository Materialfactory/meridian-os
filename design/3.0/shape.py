# the outline of the M with its dot as points, in units of its 48 x 48 box
import json, numpy as np
from shapely.geometry import LineString, Point
q=lambda a,c,b,n=60:[((1-t)**2*a[0]+2*t*(1-t)*c[0]+t*t*b[0],(1-t)**2*a[1]+2*t*(1-t)*c[1]+t*t*b[1]) for t in np.linspace(0,1,n)]
line=q((8.4,41.2),(1.7,24),(8.4,6.8))+[(24,27.3)]+q((39.6,6.8),(46.3,24),(39.6,41.2))
m=LineString(line).buffer(3.2,quad_segs=32).exterior; d=Point(24,40.2).buffer(4,quad_segs=32).exterior
json.dump(dict(m=[m.interpolate(i/900,normalized=True).coords[0] for i in range(900)],d=[d.interpolate(i/120,normalized=True).coords[0] for i in range(120)]),open('b30/shape.json','w'))
print(m.length,d.length)

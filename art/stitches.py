"""Sample the opaque parts of the supplied shield for the Blender seam geometry."""
import io
import sys
from pathlib import Path
import cairosvg
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from skimage.measure import find_contours
from PIL import Image

logo = Path(__file__).resolve().parents[1] / 'public/logos/hanbom-emblem.svg'
mask = np.pad(np.asarray(Image.open(io.BytesIO(cairosvg.svg2png(url=str(logo), output_height=1880))))[:,:,3] > 127, 16)
sd = distance_transform_edt(mask) - distance_transform_edt(~mask)
gy, gx = np.gradient(gaussian_filter(sd, 4.5))
rng = np.random.default_rng(1980)
# Space the needle drops by arc length, including the interior counters.
samples = []
for path in find_contours(sd,0):
    lengths = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    steps = np.arange(0, lengths[-1], 4.8)
    samples.append(np.array([np.interp(steps, lengths, coords) for coords in path.T]))
origin = np.concatenate(samples, axis=1)
direc = np.array([map_coordinates(g,origin,order=1) for g in (gy, gx)])
direc /= np.maximum(np.linalg.norm(direc,axis=0),1e-5)
slant = .09 + rng.normal(0,.017,origin.shape[1])
direc += np.array([-direc[1]*slant, direc[0]*slant])
# Trace a short transverse segment until it reaches the opposite edge.
test = np.arange(1,110)
positions = origin[:,:,None] + direc[:,:,None] * test
samples = map_coordinates(sd,positions,order=1)
widths = (samples < 0).argmax(axis=1)
keep = (widths >= 3) & (widths < 99)
widths = widths[keep]
t = np.linspace(0,1,17)
points = origin[:,keep,None] + direc[:,keep,None] * ((widths[:,None] + 2) * t - .8)
# Shallow domed underlay and raised lengths of floss. The ends go into the fabric.
def dome(d):
    return .006 + .028 * np.sqrt(np.clip(d / 15,0,1))
def xy(y,x):
    return (x - mask.shape[1]/2) / 500, (mask.shape[0]/2-y) / 500
z = dome(map_coordinates(sd,points,order=1))
z += np.sin(np.pi*t) * rng.uniform(.004,.010,(len(widths),1))
z[:,[0,-1]] = -.007
threads = np.stack([*xy(*points), z], -1)
# A quad mesh under the stitches also covers sharp, tightly curved tips.
iy,ix = np.mgrid[0:sd.shape[0]:2,0:sd.shape[1]:2]
d = sd[iy,ix]
ids = np.arange(d.size).reshape(d.shape)
quads = np.stack([ids[1:,:-1],ids[1:,1:],ids[:-1,1:],ids[:-1,:-1]],-1)
quads = quads[d[1:,1:]>0]
used, faces = np.unique(quads.reshape(-1),return_inverse=True)
verts = np.stack([*xy(iy,ix),np.where(d>0,dome(d)-.003,.0)],-1).reshape(-1,3)[used]
np.savez(sys.argv[1], threads=threads, verts=verts, faces=faces.reshape(-1,4))
print(len(threads),'stitches,',len(verts),'underlay vertices')

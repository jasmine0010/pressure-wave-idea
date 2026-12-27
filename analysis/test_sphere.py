import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter1d
from kwave.data import Vector
from kwave.kgrid import kWaveGrid
from kwave.kmedium import kWaveMedium
from kwave.ksource import kSource
from kwave.ksensor import kSensor
from kwave.kspaceFirstOrder import kspaceFirstOrder

N = 96
dx = 0.5e-3
c = 1424.0 # halfway between salt and fresh water
a = 5e-3
r = 20e-3
p0 = 1.0

kgrid = kWaveGrid(Vector([N, N, N]), Vector([dx, dx, dx]))
x = dx * (np.arange(N) - N//2)
X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
p0_map = p0 * (np.sqrt(X**2 + Y**2 + Z**2) < a)

medium = kWaveMedium(sound_speed=c)
source = kSource()
source.p0 = p0_map

mask = np.zeros((N, N, N), dtype=bool)
mask[88, 48, 48] = True
sensor = kSensor(mask=mask)

kgrid.makeTime(c, t_end=2.5e-5)

res = kspaceFirstOrder(kgrid, medium, source, sensor, backend="python", dtype=np.float32)
p = res["p"][0]
t = np.arange(kgrid.Nt) * kgrid.dt

p_exact = np.where(np.abs(r - c*t) < a, p0 * (r - c*t) / (2*r), 0.0)

fig, ax = plt.subplots()
ax.plot(t*1e6, p_exact, label="exact")
ax.plot(t*1e6, p, label="k-Wave")
fig.tight_layout()
fig.savefig("output/sphere_test.png", dpi=150)
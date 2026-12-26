import numpy as np
import matplotlib.pyplot as plt
import gsw
import csv
from scipy.ndimage import gaussian_filter1d
from analyze import load_mesh, to_dose, DENSITY
from kwave.data import Vector
from kwave.kgrid import kWaveGrid
from kwave.kmedium import kWaveMedium
from kwave.ksource import kSource
from kwave.ksensor import kSensor
from kwave.kspaceFirstOrder import kspaceFirstOrder


TEMP_C = 2.0
S_SALT = 18.0
D_SALT = 0.8e-9
NBINS = (190, 100, 100)
HALF_SIZE = (95, 50, 50)


def properties(S):
  alpha = gsw.alpha_wrt_t_exact(S, TEMP_C, 0)
  c = gsw.sound_speed_t_exact(S, TEMP_C, 0)
  cp = gsw.cp_t_exact(S, TEMP_C, 0)
  rho = gsw.rho_t_exact(S, TEMP_C, 0)
  gamma = alpha * c**2 / cp
  return gamma, c, rho


def get_coords():
  half_size = np.array(HALF_SIZE)
  nbins = np.array(NBINS)
  dr = half_size * 2 / nbins
  r = []
  for i in range(3):
    r.append(-half_size[i] + dr[i] * (np.arange(nbins[i]) + 0.5))
  return r


def salinity(y):
  return np.where(y < 0, S_SALT, 0.0)


def initial_pressure(edep):
  H = to_dose(edep) * DENSITY
  S = salinity(get_coords()[1])
  G, _, _ = properties(S)
  p0 = G[None, :, None] * H
  p0 = np.pad(p0, ((10, 10), (10, 10), (5, 15)))
  return p0


def boundary_width(t_sec):
  return 2 * np.sqrt(D_SALT * t_sec) * 1e3


def run(h, dx=1e-3):
  edep = load_mesh(f"output/edep_y{h}.csv")
  shape = (210, 120, 120)
  dx_mm = dx * 1e3

  y = dx_mm * (np.arange(120) - 59.5)
  _, c, rho = properties(salinity(y))
  c3d = np.broadcast_to(c[None, :, None], shape).astype(np.float32).copy()
  rho3d = np.broadcast_to(rho[None, :, None], shape).astype(np.float32).copy()

  p0 = initial_pressure(edep)

  mask = np.zeros(shape, dtype=bool)
  mask[104:106, 59:61, 105] = True

  kgrid = kWaveGrid(Vector(list(shape)), Vector([dx, dx, dx]))
  kgrid.makeTime(c3d, t_end=70e-6)
  medium = kWaveMedium(sound_speed=c3d, density=rho3d)
  source = kSource()
  source.p0 = p0
  sensor = kSensor(mask=mask)
  
  res = kspaceFirstOrder(kgrid, medium, source, sensor, backend="python", dtype=np.float32, smooth_p0=False)
  p = res["p"].mean(axis=0)
  t = np.arange(kgrid.Nt) * kgrid.dt

  fig, ax = plt.subplots()
  ax.plot(t*1e6, p)
  ax.set_xlabel("time (µs)")
  ax.set_ylabel("pressure (Pa)")
  ax.set_title(f"h = {h} mm")
  fig.tight_layout()
  fig.savefig(f"output/pt_y{h}.png", dpi=150)
  plt.close(fig)

  with open(f"output/pt_y{h}.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["time_us", "pressure_Pa"])
    for ti, pi in zip(t, p):
      writer.writerow([ti * 1e6, pi])
  
  return t, p


if __name__ == "__main__":
  fig, ax = plt.subplots()
  for h in [15, 1, 0, -1, -15]:
    print(f"--- h={h} mm ---")
    t, p = run(h)
    dt = t[1] - t[0]
    p_smooth = gaussian_filter1d(p, 0.7e-6 / dt)
    ax.plot(t*1e6, p_smooth, label=f"{h:+d} mm")
  ax.set_xlabel("time (µs)")
  ax.set_ylabel("pressure (Pa)")
  ax.legend()
  fig.tight_layout()
  fig.savefig(f"output/pt_y_all.png", dpi=150)
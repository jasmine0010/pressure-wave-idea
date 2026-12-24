# run: py -3.14 analysis/analyze.py

import math
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.axes_grid1 import make_axes_locatable

CSV_FILE = "output/edep_y0.csv"
N_EVENTS = 10000
NBINS = (190, 100, 100)
HALF_SIZE = (95, 50, 50)
DENSITY = 1000.0 # just use water for now (negligible difference)
CHARGE = 0.8e-9 # 0.8 nC

def load_mesh(filename):
  data = np.loadtxt(filename, delimiter=",", comments="#")
  return data[:,3].reshape(NBINS)

def to_dose(edep):
  energy_per_electron = edep / N_EVENTS
  electrons_per_pulse = CHARGE / 1.602e-19
  energy_per_pulse_MeV = energy_per_electron * electrons_per_pulse
  energy_per_pulse_J = energy_per_pulse_MeV * 1.602e-13

  voxel_dim = np.array(HALF_SIZE) * 2 / np.array(NBINS)
  voxel_vol = math.prod(voxel_dim) * 1e-9   # to m^3
  voxel_mass = DENSITY * voxel_vol

  return energy_per_pulse_J / voxel_mass

def axis(ax):
  n = NBINS[ax]
  d = HALF_SIZE[ax] * 2 / n
  return -HALF_SIZE[ax] + (np.arange(n) + 0.5) * d

def plot_dose(dose, coords):
  x, y, z = coords
  ratios = [len_v / len_h for len_h, len_v in [(NBINS[0], NBINS[1]), (NBINS[0], NBINS[2]), (NBINS[1], NBINS[2])]]
  fig, axes = plt.subplots(3, 1, figsize=(5, 5 * sum(ratios)), gridspec_kw={"height_ratios": ratios})

  panels = [
    (x, y, dose[:, :, NBINS[2]//2], "x (mm)", "y (mm)", "side view (z = 0)"),
    (x, z, dose[:, NBINS[1]//2, :], "x (mm)", "z (mm)", "top view (y = 0)"),
    (y, z, dose[NBINS[0]//2, :, :], "y (mm)", "z (mm)", "cross-section (x = 0)"),
  ]
  for ax, (h, v, s, xl, yl, t) in zip(axes, panels):
    im = ax.pcolormesh(h, v, s.T, shading="nearest", cmap="viridis")
    divider = make_axes_locatable(ax)
    cax = divider.append_axes("right", size="3%", pad=0.1)
    fig.colorbar(im, cax=cax, label="dose per pulse (Gy)")
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.set_title(t)
    ax.set_aspect("equal")
  axes[0].axhline(0, color="white", lw=0.8, ls="--")   # boundary
  axes[2].axhline(0, color="white", lw=0.8, ls="--")

  fig.tight_layout()
  fig.savefig("output/dose_y0.png", dpi=150)
  plt.show()


if __name__ == "__main__":
  edep = load_mesh(CSV_FILE)
  dose = to_dose(edep)
  coords = (axis(0), axis(1), axis(2))
  plot_dose(dose, coords)
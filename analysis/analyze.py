# run: py -3.14 analysis/analyze.py

import math
import csv
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.axes_grid1 import make_axes_locatable
from scipy.optimize import curve_fit


N_EVENTS = 1000000
NBINS = (190, 100, 100)
HALF_SIZE = (95, 50, 50)
DENSITY = 1000.0 # just use water for now (negligible difference)
CHARGE = 0.8e-9 # 0.8 nC
CP = 4200.0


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


def fresh_salt_split(edep):
  ny = NBINS[1]
  salt = edep[:, :ny//2, :].sum()
  fresh = edep[:, ny//2:, :].sum()
  total = salt + fresh
  return salt/total, fresh/total


def axis(ax):
  n = NBINS[ax]
  d = HALF_SIZE[ax] * 2 / n
  return -HALF_SIZE[ax] + (np.arange(n) + 0.5) * d


def gauss(u, A, mu, sigma):
  return A * np.exp(-(u - mu)**2 / (2 * sigma**2))

"""
def fit_width(dose, coords, beam_y=0.0, band_y=2.0):
  x, y, z = coords
  y_mask = np.abs(y - beam_y) <= band_y

  sigmas, errs = [], []
  for i in range(len(x)):
    profile = dose[i, y_mask, :].mean(0) # that's y not x
    p, cov = curve_fit(gauss, z, profile, p0=[profile.max(), 0.0, 5.0])
    sigmas.append(abs(p[2]))
    errs.append(np.sqrt(cov[2, 2]))

  np.savetxt("output/sigma_vs_x_y0.csv", np.column_stack([x, sigmas, errs]), delimiter=",", header="x_mm,sigma_mm,sigma_err_mm")
  return np.array(sigmas), np.array(errs)


def highland(x, sigma0=5.0, cp=200.0, X0=360.8, x0=-95.0):
  d = x - x0
  theta0 = 13.6/cp * np.sqrt(d/X0) * (1 + 0.038 * np.log(d/X0))
  return np.sqrt(sigma0**2 + (theta0 * d / np.sqrt(3))**2)
"""

def plot_dose(dose, coords, beam_y):
  x, y, z = coords
  ratios = [len_v / len_h for len_h, len_v in [(NBINS[0], NBINS[1]), (NBINS[0], NBINS[2]), (NBINS[1], NBINS[2])]]
  fig, axes = plt.subplots(3, 1, figsize=(5, 5 * sum(ratios)), gridspec_kw={"height_ratios": ratios})

  panels = [
    (x, y, dose[:, :, NBINS[2]//2], "x (mm)", "y (mm)", "side view (z = 0)"),
    (x, z, dose[:, NBINS[1]//2, :], "x (mm)", "z (mm)", "top view (y = 0)"),
    (z, y, dose[NBINS[0]//2, :, :].T, "z (mm)", "y (mm)", "cross-section (x = 0)"),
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
  fig.savefig(f"output/dose_y{beam_y}.png", dpi=150)
  plt.close(fig)

"""
def plot_fit(dose, coords):
  x = coords[0]
  sigmas, errs = fit_width(dose, coords, beam_y=0.0)

  fig, ax = plt.subplots()
  ax.errorbar(x, sigmas, yerr=errs, fmt="o", ms=3, label="gaussian fit")
  ax.plot(x, highland(x), label="highland prediction")
  ax.set_xlabel("x (mm)")
  ax.set_ylabel("beam σ in z (mm)")
  ax.legend()
  fig.savefig("output/sigma_vs_x_y0.png", dpi=150)
  plt.close(fig)
"""

def summarize(h, dose, edep):
  entrance = dose[:5, NBINS[1]//2+h-1 : NBINS[1]//2+h+1, NBINS[1]//2-1:NBINS[1]//2+1].mean()
  exit_ = dose[-5:, NBINS[1]//2+h-1 : NBINS[1]//2+h+1, NBINS[1]//2-1:NBINS[1]//2+1].mean()
  salt_frac, fresh_frac = fresh_salt_split(edep)
  return {
    "h_mm": h,
    "entrance_Gy": entrance,
    "exit_Gy": exit_,
    "dT_mK": entrance / CP * 1000,
    "salt_energy_pct": salt_frac * 100
  }


if __name__ == "__main__":
  rows=[]
  fig, ax = plt.subplots()
  for h in [15, 1, 0, -1, -15]:
    edep = load_mesh(f"output/edep_y{h}.csv")
    dose = to_dose(edep)
    coords = (axis(0), axis(1), axis(2))
    plot_dose(dose, coords, h)
    salt_frac, fresh_frac = fresh_salt_split(edep)
    ax.plot(coords[1], edep.sum(axis=(0, 2)) / N_EVENTS, label=f"{h:+d} mm")
    rows.append(summarize(h, dose, edep))
  
  ax.set_xlabel("y (mm)")
  ax.set_ylabel("energy per electron per mm (MeV)")
  ax.axvline(0, color="gray", lw=0.8, ls="--")
  ax.legend()
  fig.savefig("output/y_profiles.png", dpi=150)

  with open("output/summary.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

  print(f"{'h (mm)':>7} {'entr (Gy)':>10} {'exit (Gy)':>10} {'dT (mK)':>8} {'salt %':>7}")
  for r in rows:
      print(f"{r['h_mm']:>+7d} {r['entrance_Gy']:>10.3f} {r['exit_Gy']:>10.3f} {r['dT_mK']:>8.3f} {r['salt_energy_pct']:>7.1f}")
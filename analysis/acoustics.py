import numpy as np
import scipy.ndimage.gaussian_filter1d, scipy.special.erfc
import gsw
import matplotlib.pyplot as plt

def initial_pressure(edep):
  beta_fresh = gsw.alpha_wrt_t_exact(0, 2, 0)
  beta_salt = gsw.alpha_wrt_t_exact(18, 2, 0)
  c_fresh = gsw.sound_speed_t_exact(0, 2, 0)
  c_salt = gsw.sound_speed_t_exact(18, 2, 0)
  cp_fresh = gsw.cp_t_exact(0, 2, 0)
  cp_salt = gsw.cp_t_exact(18, 2, 0)
  
  p0_fresh = edep * (beta_fresh * c_fresh**2 / cp_fresh)
  p0_salt = edep * (beta_salt * c_salt**2 / cp_salt)

  return p0_fresh, p0_salt

def propagate():
  return
### Pressure wave idea

Simulation of a 200 MeV electron pulse moving along the boundary between a fresh water and salt water layer, at 2℃. The salt water layer expands while the fresh water layer shrinks, sending pressure waves of opposite signs. A hydrophone 5cm away detects the pressure waves.

DetectorConstruction.cc (Geometry) + PrimaryGeneratorAction.cc (Beam) --> edep.csv --> analyze.py + kwave_sim.py (PDE)

- x: along the beam
- y: vertical
- z: across the beam

### Build and run
```bash
git clone https://github.com/jasmine0010/pressure-wave-idea
cd pressure-wave-idea
cmake -S . -B build
cmake --build build -j4
cd build
./tanksim run.mac
cd ..
mkdir -p output && cp build/edep_y*.csv output/
```

### Analyze
```powershell
cd C:\Users\<you>\Documents\pressure-wave-idea      # linux/mac: skip
py analysis/analyze.py      # linux/mac: python3 analysis/analyze.py
```

### k-wave PDE
```powershell
py -3.13 -m venv .venv-kwave
.\.venv-kwave\Scripts\python.exe -m pip install k-wave-python gsw
.\.venv-kwave\Scripts\python.exe analysis/kwave_sim.py
```

### sphere test
```powershell
.\.venv-kwave\Scripts\python.exe analysis/test_sphere.py
```

<br><br>

### Geant4
#### DetectorConstruction.cc (Geometry)
Wall thickness: 5mm (pyrex glass)

Tank dimensions: 20cm x 16cm x 16cm (including glass)

World dimensions: 60cm x 40cm x 40cm (air)

Layers: fresh water above, salt water below (both 19cm x 7.5cm x 15cm because glass is 5mm)

<br>

Water (built-in)

Salt water

- 0.982 share fresh water
- Density 1.0132g/cm^3 (1000 / [(18/2.16)*0.6 + (982/1)])
- 0.00708 share Na
- 0.01092 share Cl

(NaCl is 39.3% Na and 60.7% Cl)

<br>

#### PrimaryGeneratorAction.cc (Particles)

Electron beam

- Points in the x direction
- 200 MeV
- 5cm away from tank (starts at x = -15cm)
- 5mm spread (Gaussian, for y and z directions)

<br>

#### tanksim.cc

Physics list: FTFP_BERT, EM option 4

<br><br>

### Python

#### analyze.py

- N_EVENTS: number of electrons (1000000)
- NBINS: number of bins/voxels along each axis (190, 100, 100)
- HALF_SIZE (mm): distance from the center of the mesh to the edge (95, 50, 50)
- DENSITY (kg/m^3): density of water (1000.0)
- CP (J/(kg*K)): specific heat capacity (4200.0)
- CHARGE (C): charge per pulse (0.8e-9)


##### to_dose()

Everything is computed for each voxel (therefore 3D array). To keep it concise, I won't explicitly state "per voxel" for the calculations.

```
dose[i,j,k] (Gy) = edep[i,j,k] / N_EVENTS * (CHARGE / e) * 1.602e-13 / (DENSITY * V_voxel)
                     <   MeV per   >    < electrons >  < convert >  < voxel mass (kg) >
                        electron          per pulse       to J
                         
                        < energy (MeV) per pulse >
```

Where:

- edep[i,j,k] is the energy (MeV) deposited in voxel(i,j,k) over all simulated events
- N_EVENTS is the number of simulated electrons
- CHARGE is charge per pulse
- e is charge of an electron
- 1.602e-13 is the conversion factor from MeV to J
- DENSITY is the density of water (see above section)
- V_voxel is the volume of a voxel

Specifics:

edep[i,j,k] / N_EVENTS gives the average energy (MeV) deposited by each electron, and CHARGE / e is the number of electrons in a CLEAR beam pulse. Therefore, (edep[i,j,k] / N_EVENTS) * (CHARGE / e) gives the energy deposited by one CLEAR pulse. The dimensions of each voxel are obtained with MESH_DIMENSIONS / NUM_VOXELS_PER_AXIS (not the actual variables in the code). The product of the three dimensions then gives each voxel's volume, which is then multiplied by DENSITY to get the voxel mass. Finally, the energy deposited in one CLEAR pulse is divided by voxel mass to get the dose.

***The DENSITY of water is used for both layers because there's virtually no difference in the result. Also, it doesn't affect the pressure calculation anyway because the k-wave PDE multiplies the dose by DENSITY again, so it cancels.

##### fresh_salt_split(edep)

- edep[i,j,k]: 3D array containing the energy (MeV) deposited in voxel(i,j,k) over all simulated events

The function splits edep into a fresh water layer and a salt water layer at y = 0 (voxel row ny//2 in code), then computes the sum for each. It returns each layer's deposited energy divided by the entire mesh's total deposited energy.

##### axis(ax)

- ax: 0, 1, or 2 corresponding to the x, y, or the z axis, respectively
Returns the center (mm) of each voxel along that axis, with 0 being the center of the mesh.
E.g. for axis(0), it returns -94.5, -93.5, ... 93.5, 94.5 mm

<br>

#### test_sphere.py

Checks k-wave set up against a known answer.
A ball of water (radius a = 5mm) with initial pressure being 1 Pa in 48mm x 48mm x 48mm cube of uniform medium (c = 1424 m/s), and the pressure is recorded 20mm away from its center. The final pressure can be modeled with:

p(r, t) = p_0(r - ct) / (2r) when |r - ct| < a, otherwise 0

t is a 1D array containing all times, obtained from Nt (number of steps) and dt (time step) that the library gives.
The final plot should show a simulated curve similar to the idealized curve.

<br>

#### kwave_sim.py

Same structure as test_sphere.py. The gsw library is used to get properties of salt water.

##### properties(S)

Returns the grüneisen parameter, sound speed, and density of a material with salinity S and temperature of 2 ℃.

- alpha: thermal expansion coefficient
- c: sound speed
- cp: specific heat capacity
- rho: density
- gamma: grüneisen parameter (alpha * c^2 / cp)

##### get_coords()

Returns the center (mm) of all voxels as three 1D arrays, with 0 being the center of the mesh. Same as axis() in analyze.py but for all axes.

##### salinity(y)

Returns the salinity (g/kg) at each height in the 1D array y (mm). It uses salt water's salinity (18 g/kg) for y < 0 and 0 for y >= 0.

##### initial_pressure(edep)

Returns the initial pressure (Pa) at each voxel as a 3D array, calculated as:

```
P0 = gamma * H
```

Where:

- gamma is the grüneisen parameter for salt or fresh water
- H is the heat deposited per unit volume (J/m^3), or dose * DENSITY

##### run(h, dx=1e-3)

- Grid of 210mm x 120mm x 120mm
- Voxels are 1mm x 1mm x 1mm by default
- c3d and rho3d: sound speed and density profile, broadcasted to be a 3D array (since k-wave asks for 3D array)
- hydrophone measurement: the average of 4 voxels 5cm away from the beam
- t_end: when the simulation should end (in this case 70µs)
It outputs pt_y{h}.csv, containing the measured pressure at each time, and pt_y{h}.png, measured pressure plotted against time.

<br>

#### run.mac

- `/run/numberOfThreads 8`: run on 8 CPU cores
- `/run/initialize`: builds geometry and physics
- `/score/create/boxMesh tankMesh`: creates scoring mesh called tankMesh
- `/score/mesh/boxSize 95. 50. 50. mm`: specify half-lengths of the scoring mesh
- `/score/mesh/nBin 190 100 100`: specify the number of voxels along each axis for the scoring mesh
- `/score/quantity/energyDeposit eDep MeV`: tell scoring mesh to record deposited energy in MeV
- `/control/foreach height.mac h "15 1 0 -1 -15"`: loop that runs the height.mac macro for each height

<br>

#### height.mac

- `/tank/beamY {h} mm`: set height of beam
- `/run/beamOn 1000000`: run simulation with 10^6 electrons
- `/score/dumpQuantityToFile tankMesh eDep edep_y{h}.csv`: store deposited energy in edep_y{h}.csv

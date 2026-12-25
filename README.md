## build and run
wsl terminal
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

## analyze
in powershell
```powershell
cd C:\Users\<you>\Documents\pressure-wave-idea      # linux/mac: skip
py analysis/analyze.py      # linux/mac: python3 analysis/analyze.py
```
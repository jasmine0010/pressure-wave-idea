#include "DetectorConstruction.hh"

#include "G4Box.hh"
#include "G4LogicalVolume.hh"
#include "G4NistManager.hh"
#include "G4PVPlacement.hh"
#include "G4SystemOfUnits.hh"

namespace TankSim
{

G4VPhysicalVolume* DetectorConstruction::Construct()
{
  G4NistManager* nist = G4NistManager::Instance();
  
  G4double wall = 5*mm;
  G4double hx = 10*cm, hy = 8*cm, hz = 8*cm; // half lengths
  G4double ix = hx - wall, iy = hy - wall, iz = hz - wall;
  /*
    18g salt per kg salt water stated in doc -> 18/1000=0.018 salt mass fraction, 1-0.018=0.982 water

    salt dissolves so the real amount of volume it adds is less than its original volume
    assuming 1000g salt water and dissolved salt takes up 60% of its original volume
    1000 / [(18/2.16)*0.6 + 982] ~= 1.0132 g/cm^3

    NaCl molecule is 39.3% Na and 60.7% Cl by mass -> multiply by 0.018 for fraction in salt water
  */
  G4Material* freshWater = nist->FindOrBuildMaterial("G4_WATER");
  G4Material* saltWater = new G4Material("SaltWater", 1.0132*g/cm3, 3);
  saltWater->AddMaterial(freshWater, 0.982);
  saltWater->AddElement(nist->FindOrBuildElement("Na"), 0.00708);
  saltWater->AddElement(nist->FindOrBuildElement("Cl"), 0.01092);

  G4Material* glass = nist-> FindOrBuildMaterial("G4_Pyrex_Glass");

  G4bool checkOverlaps = true;

  G4Material* worldMaterial = nist->FindOrBuildMaterial("G4_AIR");
  auto solidWorld = new G4Box("World", 30*cm, 20*cm, 20*cm);
  auto logicWorld = new G4LogicalVolume(solidWorld, worldMaterial, "World");
  auto physWorld = new G4PVPlacement(nullptr, G4ThreeVector(), logicWorld, "World", nullptr, false, 0, checkOverlaps);

  auto solidGlass = new G4Box("Glass", hx, hy, hz); // goes from -hx to hx
  auto logicGlass = new G4LogicalVolume(solidGlass, glass, "Glass");

  auto solidFreshWater = new G4Box("freshWater", ix, iy/2, iz);
  auto logicFreshWater = new G4LogicalVolume(solidFreshWater, freshWater, "FreshWater");

  auto solidSaltWater = new G4Box("SaltWater", ix, iy/2, iz);
  auto logicSaltWater = new G4LogicalVolume(solidSaltWater, saltWater, "SaltWater");

  new G4PVPlacement(nullptr, G4ThreeVector(), logicGlass, "Glass", logicWorld, false, 0, checkOverlaps);
  new G4PVPlacement(nullptr, G4ThreeVector(0, iy/2, 0), logicFreshWater, "FreshWater", logicGlass, false, 0, checkOverlaps);
  new G4PVPlacement(nullptr, G4ThreeVector(0, -iy/2, 0), logicSaltWater, "SaltWater", logicGlass, false, 0, checkOverlaps);

  fScoringVolume = logicFreshWater;

  return physWorld;
}

}
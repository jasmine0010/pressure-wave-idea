#include "DetectorConstruction.hh"

#include "G4Box.hh"
#include "G4LogicalVolume.hh"
#include "G4NistManager.hh"
#include "G4PVPlacement.hh"
#include "G4SystemOfUnits.hh"

namespace B1
{

G4VPhysicalVolume* DetectorConstruction::Construct()
{
  G4NistManager* nist = G4NistManager::Instance();

  G4double envSizeXY = 20 * cm, envSizeZ = 30 * cm;
  G4Material* envMaterial = nist->FindOrBuildMaterial("G4_WATER");

  G4bool checkOverlaps = true;

  G4double worldSizeXY = 1.2 * envSizeXY;
  G4double worldSizeZ = 1.2 * envSizeZ;
  G4Material* worldMaterial = nist->FindOrBuildMaterial("G4_AIR");

  auto solidWorld = new G4Box("World", 0.5 * worldSizeXY, 0.5 * worldSizeXY, 0.5 * worldSizeZ);

  auto logicWorld = new G4LogicalVolume(solidWorld, worldMaterial, "World");

  auto physWorld = new G4PVPlacement(nullptr, G4ThreeVector(), logicWorld, "World", nullptr, false, 0, checkOverlaps);

  auto solidEnv = new G4Box("Envelope", 0.5 * envSizeXY, 0.5 * envSizeXY, 0.5 * envSizeZ);

  auto logicEnv = new G4LogicalVolume(solidEnv, envMaterial, "Envelope");

  new G4PVPlacement(nullptr, G4ThreeVector(), logicEnv, "Envelope", logicWorld, false, 0, checkOverlaps);

  return physWorld;
}

}
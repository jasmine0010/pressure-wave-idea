// run: cmake --build ~/tanksim-build -j4 && cd ~/tanksim-build && ./tanksim run.mac

#include "ActionInitialization.hh"
#include "DetectorConstruction.hh"
#include "FTFP_BERT.hh"
#include "G4EmStandardPhysics_option4.hh"
#include "G4ScoringManager.hh"

#include "G4RunManagerFactory.hh"
#include "G4SteppingVerbose.hh"
#include "G4UImanager.hh"

using namespace TankSim;

int main(int argc, char** argv)
{
  G4int precision = 4;
  G4SteppingVerbose::UseBestUnit(precision);

  auto runManager = G4RunManagerFactory::CreateRunManager(G4RunManagerType::Default);
  G4ScoringManager::GetScoringManager();

  runManager->SetUserInitialization(new DetectorConstruction());

  auto physicsList = new FTFP_BERT;
  physicsList->ReplacePhysics(new G4EmStandardPhysics_option4); // max accuracy model
  runManager->SetUserInitialization(physicsList);

  runManager->SetUserInitialization(new ActionInitialization());

  auto UImanager = G4UImanager::GetUIpointer();
  if (argc > 1) {
    G4String command = "/control/execute ";
    UImanager->ApplyCommand(command + argv[1]);
  } else {
    G4cout << "Usage: ./tanksim run.mac" << G4endl;
  }

  delete runManager;
}
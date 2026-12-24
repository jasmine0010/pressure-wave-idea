#ifndef TANKSIMSTEPPINGACTION_H
#define TANKSIMSTEPPINGACTION_H

#include "G4UserSteppingAction.hh"

class G4Step;

namespace TankSim
{

class EventAction;

class SteppingAction : public G4UserSteppingAction
{
  public:
    SteppingAction(EventAction* eventAction);
    ~SteppingAction() override = default;

    void UserSteppingAction(const G4Step*) override;

  private:
    EventAction* fEventAction = nullptr;
};

}

#endif

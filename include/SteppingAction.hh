#ifndef B1STEPPINGACTION_H
#define B1STEPPINGACTION_H

#include "G4UserSteppingAction.hh"

class G4Step;

namespace B1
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

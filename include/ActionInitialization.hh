#ifndef TANKSIMACTIONINITIALIZATION_H
#define TANKSIMACTIONINITIALIZATION_H

#include "G4VUserActionInitialization.hh"

namespace TankSim
{

class ActionInitialization : public G4VUserActionInitialization
{
  public:
    ActionInitialization() = default;
    ~ActionInitialization() override = default;

    void BuildForMaster() const override;
    void Build() const override;
};

}

#endif

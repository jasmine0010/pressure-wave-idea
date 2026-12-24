#ifndef B1ACTIONINITIALIZATION_H
#define B1ACTIONINITIALIZATION_H

#include "G4VUserActionInitialization.hh"

namespace B1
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

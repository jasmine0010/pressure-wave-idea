#include "ActionInitialization.hh"
#include "PrimaryGeneratorAction.hh"

namespace TankSim
{

void ActionInitialization::BuildForMaster() const
{
}

void ActionInitialization::Build() const
{
  SetUserAction(new PrimaryGeneratorAction);
}

}
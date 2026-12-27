#pragma once

class CVehicle;

// Experimental render-only replacement for script-created mission vehicles.
// The vehicle's model index, native subclass, handling and collision stay unchanged.
void RainbomizerApplyMissionVehicleVisual(CVehicle *vehicle);
int32 RainbomizerGetMissionVehicleVisualModel(const CVehicle *vehicle);
void RainbomizerReleaseMissionVehicleVisual(CVehicle *vehicle);

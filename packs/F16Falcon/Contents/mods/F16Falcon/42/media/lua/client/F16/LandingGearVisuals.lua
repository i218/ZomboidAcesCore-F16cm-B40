require "F16/LandingGearState"
require "F16/MotionDefinition"
require "VSC/GearVisuals"
VSC.AircraftSystems.bind('Base.VSCF16Block40','gearVisuals',{state=F16.LandingGearState,motion=F16.MotionDefinition})

require "F16/MotionDefinition"
require "F16/LandingGearState"
require "F16/WaterMaterials"
require "VSC/MotionParts"
F16.MotionParts=VSC.MotionParts.new{motion=F16.MotionDefinition,gear=F16.LandingGearState,water=F16.WaterMaterials}
return F16.MotionParts

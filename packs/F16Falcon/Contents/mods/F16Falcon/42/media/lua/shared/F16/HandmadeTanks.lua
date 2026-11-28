require "F16/LoadoutDefinition"
require "VSC/CraftedComponents"
require "VSC/AircraftSystems"
F16=F16 or {};F16.HandmadeTanks=VSC.CraftedComponents.new{
 tanks=F16.LoadoutDefinition.tanks,parts=F16.LoadoutDefinition.externalParts,qualityKey='f16BuildQuality',
 pods={['Base.VSCF16PassengerPod']=true,['Base.VSCF16PassengerPodChute']=true,
 ['Base.VSCF16CargoDIY300']=true,['Base.VSCF16CargoDIY370']=true,['Base.VSCF16CargoDIY600']=true},
 donors={['Base.VSCF16PassengerPod']=true},upgrades={['Base.VSCF16PassengerPodChute']=true}}
VSC.AircraftSystems.bind('Base.VSCF16Block40','crafting',F16.HandmadeTanks)
return F16.HandmadeTanks

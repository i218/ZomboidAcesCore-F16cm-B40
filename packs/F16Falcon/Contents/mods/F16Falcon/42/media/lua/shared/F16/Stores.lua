require "F16/LoadoutDefinition"
require "F16/Cargo"
require "F16/HandmadeTanks"
require "F16/PassengerPods"
require "VSC/Stores"
F16.Stores=VSC.Stores.new{script='Base.VSCF16Block40',definition=F16.LoadoutDefinition,crafting=F16.HandmadeTanks,pods=F16.PassengerPods,cargo=F16.Cargo,
 signatureParts={'VSCF16Tailhook','VSCF16TankCasing','VSCF16Radome','VSCF16Radar'},visibleParts={'VSCF16Radome','VSCF16Tailhook'},planKey='f16LoadoutPlan',createdKey='f16StoreCreated',
 spawnPairs={{1,9,role='weapon'},{2,8,role='weapon'},{3,7,role='weapon'},{4,6,role='tank'}},centreStation=5,centreGallons=300,auxStations={'10','11'},
 structure=function(v,part)if F16.Structure then F16.Structure.init(v,part)end end}
VSC.AircraftSystems.bind('Base.VSCF16Block40','stores',F16.Stores)
return F16.Stores

-- Use the original Knox hangar site while its vanilla map cells remain intact.
if isClient()then return end
require "VSC/WorldSpawns"
require "F16/StorageProfiles"
if not VSC.WorldSpawnZones then print('[F16] automatic placement skipped: map-aware Project Aces Core required');return end
VSC.WorldSpawns.register{
 id='F16/BrandenburgAirfield/v1',script='Base.VSCF16Block40',
 x=925,y=6137,z=0,direction='N',halfWidth=5,halfLength=7,
 indoor=true,storage=VSC.AircraftStorage and 'hangar' or nil,mapGuard={directory='Muldraugh, KY'},
 fallback={multiple=true,onlyWithoutBaseWorld=true,halfWidth=6,halfLength=9,zoneNames={'Army','ArmyDesert','Military','MilitaryBase','AirForce','AirBase'}},
}

-- Prefer the original airfield only while its vanilla map cells remain intact.
if isClient()then return end
require "VSC/WorldSpawns"
require "F16/StorageProfiles"
if not VSC.WorldSpawnZones then print('[F16] automatic placement skipped: map-aware Project Aces Core required');return end
VSC.WorldSpawns.register{
 id='F16/BrandenburgAirfield/v1',script='Base.VSCF16Block40',
 x=925,y=6137,z=0,direction='N',halfWidth=6,halfLength=9,
 mapGuard={directory='Muldraugh, KY'},
 fallback={multiple=true,onlyWithoutBaseWorld=true,zoneNames={'Army','ArmyDesert','Military','MilitaryBase','AirForce','AirBase'}},
}
if VSC.AircraftStorage then
 VSC.WorldSpawns.register{
  id='F16/LouisvilleAirportHangar/v1',script='Base.VSCF16Block40',
  x=15432,y=2605,z=0,direction='N',halfWidth=6,halfLength=9,
  indoor=true,storage='hangar',mapGuard={directory='Muldraugh, KY'},
 }
end

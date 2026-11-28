require 'VSC/AircraftStorage'

local S=VSC.AircraftStorage
local hidden={all=true}
local interior={models={debugInstruments=true,debugStructure=true}}
local common={
    VSCMotionCanopyGlass=hidden,VSCFixedRearGlass=hidden,
    VSCMotionEngineFan=hidden,VSCEjectionSeatVisual=hidden,
    VSCDisplayOff=hidden,VSCDisplayDay=hidden,VSCDisplayNight=hidden,
    VSCInstrumentDay=hidden,VSCInstrumentNight=hidden,
    VSCEjectionSafety=hidden,
}
for n=1,11 do common[string.format('VSCTextureBody%02d',n)]=interior end
local cockpit={'VSCCockpit','VSCGauge','VSCHUD','VSCForwardWear','VSCRearWear'}
local transport={}
for _,name in ipairs(cockpit)do transport[#transport+1]=name end
for _,name in ipairs({'VSCEffectJet','VSCEffectAfterburner','VSCEffectInternalFire','VSCEffectVortex','VSCEffectVapor'})do
    transport[#transport+1]=name
end
local function canPack(vehicle)
    local canopy=vehicle:getPartById('VSCF16Canopy')
    local door=canopy and canopy:getDoor()
    return canopy and canopy:getInventoryItem()~=nil and door and not door:isOpen()
end
S.register('Base.VSCF16Block40',{
    hangar={cover='VSCF16StorageCanvas',parts=common,prefixes=cockpit},
    transport={cover='VSCF16StorageCanvas',parts=common,prefixes=transport,canPack=canPack},
})

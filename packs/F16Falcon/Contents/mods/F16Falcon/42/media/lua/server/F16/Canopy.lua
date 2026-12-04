-- Creation only: loading, repairing or reinitialising an aircraft must not
-- replace a canopy removed by its owner or released during ejection.
F16=F16 or {}
F16.Canopy={}
function F16.Canopy.init(vehicle,part)
    if isClient() or vehicle:getScriptName()~='Base.VSCF16Block40' then return end
    local data=part:getModData()
    if data.f16CanopyInitialized then return end
    local door=part:getDoor()
    if not door then return end
    if not part:getInventoryItem() then
        local item=instanceItem('Base.VSCF16Canopy')
        if not item then return end
        part:setInventoryItem(item)
        door:setOpen(false);door:setLocked(false);door:setLockBroken(false)
        vehicle:transmitPartItem(part);vehicle:transmitPartDoor(part)
    end
    data.f16CanopyInitialized=true
    vehicle:transmitPartModData(part)
end

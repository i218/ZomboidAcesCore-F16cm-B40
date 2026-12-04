F16=F16 or {}
F16.Radio={}
-- Creation only: saved channels, power state and deliberate removal survive reload.
function F16.Radio.create(vehicle,part)
    if isClient() or vehicle:getScriptName()~="Base.VSCF16Block40" then return end
    if not part:getInventoryItem() then
        local item=instanceItem("Base.HamRadio2")
        if not item then print("[F16] military HAM radio item unavailable");return end
        part:setRandomCondition(item)
        part:setInventoryItem(item)
    end
    -- Prefitting prevents vanilla's non-Police downgrade to HamRadio1. Let the
    -- native callback attach DeviceData, vehicle power and emergency presets.
    Vehicles.Create.Radio_HAM(vehicle,part)
end

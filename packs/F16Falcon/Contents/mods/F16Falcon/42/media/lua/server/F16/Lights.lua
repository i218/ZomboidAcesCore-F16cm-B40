-- Native forward lights, initialized once without repairing bulbs removed by the player.
F16=F16 or {}
F16.Lights={}
function F16.Lights.init(vehicle,part)
    if vehicle:getScriptName()~="Base.VSCF16Block40" then return end
    if not isClient() then
        local data=part:getModData()
        if not data.f16LandingLightInitialized then
            if not part:getInventoryItem() then
                local bulb=instanceItem("Base.LightBulb")
                if not bulb then print("[F16] landing light bulb unavailable");return end
                part:setInventoryItem(bulb)
                vehicle:transmitPartItem(part)
            end
            data.f16LandingLightInitialized=true
            vehicle:transmitPartModData(part)
        end
    end
    -- Stock update callback handles battery charge, bulb presence and condition.
    VehicleUtils.initHeadlightWithoutItem(vehicle,part)
end

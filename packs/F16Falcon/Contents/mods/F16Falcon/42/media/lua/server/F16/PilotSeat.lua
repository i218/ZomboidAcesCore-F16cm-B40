-- Fixed prototype seat, created/initialised on the authority only.
-- Retains an existing item and cargo; the fixed seat is independent of the native canopy door.
require "F16/SurvivalKit"
F16=F16 or {}
F16.PilotSeat={}
function F16.PilotSeat.ensure(vehicle,part)
    if isClient() or vehicle:getScriptName()~="Base.VSCF16Block40" then return end
    if part:getInventoryItem() then F16.SurvivalKit.ensure(vehicle,part);return end
    if part:getModData().f16SeatEjected then return end
    local item=instanceItem("Base.VSCF16EjectionSeat")
    if not item then
        print("[F16] ERROR: built-in pilot seat item unavailable")
        return
    end
    part:setInventoryItem(item)
    vehicle:transmitPartItem(part)
    F16.SurvivalKit.ensure(vehicle,part)
    print("[F16] built-in pilot seat installed")
end

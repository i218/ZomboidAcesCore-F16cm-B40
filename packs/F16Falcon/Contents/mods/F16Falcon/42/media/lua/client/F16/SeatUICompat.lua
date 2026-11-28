require "VSC/SeatWindow"
require "Vehicles/ISUI/ISCarMechanicsOverlay"
ISCarMechanicsOverlay.CarList['Base.VSCF16Block40']={imgPrefix='vsc_f16_',x=0,y=0}
ImageScale['vsc_f16_']=1.0
local function diagnose(ui,seat,stage)
    local vehicle=ui.vehicle
    if not vehicle or vehicle:getScriptName()~="Base.VSCF16Block40" then return end
    local ok,reason=pcall(function()
        local part=vehicle:getPartForSeatContainer(seat)
        local item=part and part:getInventoryItem()
        local texture=getTexture("media/textures/Vehicles/VSC_F16Block40.png")
        print("[F16] "..stage.." seat="..tostring(seat).." part="..tostring(part~=nil)
            .." installed="..tostring(vehicle:isSeatInstalled(seat)).." item="..tostring(item and item:getFullType())
            .." occupied="..tostring(vehicle:isSeatOccupied(seat)).." blocked="..tostring(vehicle:isEnterBlocked(ui.character,seat))
            .." z="..tostring(vehicle:getZ()).." atlas="..tostring(texture~=nil).." shader=vsc_aircraft")
    end)
    if not ok then print("[F16] diagnostics unavailable: "..tostring(reason)) end
end
VSC.AircraftSystems.bind('Base.VSCF16Block40','seatWindow',{radius=14.4/2+2,diagnose=diagnose})
require "F16/SeatDiagram"

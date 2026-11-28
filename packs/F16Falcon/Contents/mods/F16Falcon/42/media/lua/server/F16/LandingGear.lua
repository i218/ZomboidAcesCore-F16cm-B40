require "F16/LandingGearState"
F16.LandingGear={vehicles=setmetatable({},{__mode="k"})}
local G,S=F16.LandingGear,F16.LandingGearState
local function authority(vehicle)
    return not isClient() and vehicle:getScriptName()=="Base.VSCF16Block40"
end
function G.sync(vehicle)
    if not authority(vehicle) then return end
    S.watch(vehicle)
end
function G.init(vehicle,part)
    if authority(vehicle) then G.vehicles[vehicle]=true;G.sync(vehicle) end
end
function G.createWheel(vehicle,part)
    if not authority(vehicle) then return end
    Vehicles.Create.Tire(vehicle,part);G.init(vehicle,part)
end
function G.createStrut(vehicle,part)
    if not authority(vehicle) then return end
    Vehicles.Create.Default(vehicle,part);G.init(vehicle,part)
end
function G.changed(vehicle,part)
    if authority(vehicle) then G.vehicles[vehicle]=true;G.sync(vehicle) end
end
function G.installWheel(vehicle,part)
    Vehicles.InstallComplete.Tire(vehicle,part);G.changed(vehicle,part)
end
function G.uninstallWheel(vehicle,part,item)
    Vehicles.UninstallComplete.Tire(vehicle,part,item);G.changed(vehicle,part)
end
return G

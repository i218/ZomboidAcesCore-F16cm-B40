require "VSC/IsometricOverlay"
require "F16/IsometricModels"
require "F16/IsometricContours"
VSC.AircraftSystems.bind("Base.VSCF16Block40","isometric",{models=F16.IsometricModels,contours=F16.IsometricContours,radius=11})

local function registerMaterials()
    if type(VSCRegisterIsometricMaterial) ~= "function" then return end
    for name, model in pairs(F16.IsometricModels) do
        local material = model.material
        if not model.overlayOnly and (material:match("^vsc_f16_aircraft_%x+$")
                or material:match("^vsc_f16_surface_%x+$")) then
            VSCRegisterIsometricMaterial("Base." .. name, material)
        end
    end
end

Events.OnGameStart.Add(registerMaterials)

local media="packs/F16Falcon/Contents/mods/F16Falcon/42/media/lua/"
local function requireModule(name)
    if name:match("^F16/") then return dofile(media.."shared/"..name..".lua") end
    assert(name=="VSC/IsometricOverlay",name)
end
require=requireModule

local bound, start
local registered={}
VSC={AircraftSystems={bind=function(script,system,definition)
    assert(script=="Base.VSCF16Block40" and system=="isometric" and not bound)
    bound=definition
end}}
Events={OnGameStart={Add=function(callback) start=callback end}}

dofile(media.."client/F16/Isometric.lua")
assert(bound.models==F16.IsometricModels and bound.contours==F16.IsometricContours)
start() -- Lua-only mode has no Java material registration.
function VSCRegisterIsometricMaterial(name,material)
    assert(not registered[name],"duplicate material registration: "..name)
    registered[name]=material
end
start()

local body="VSC_F16Airframe_Body"
assert(registered["Base."..body]==bound.models[body].material)
local overlay="VSC_F16Airframe_Detail04NoSeatNoFormation"
assert(bound.models[overlay].overlayOnly and not registered["Base."..overlay])
assert(bound.models.VSC_F16StorageDrape and not registered["Base.VSC_F16StorageDrape"])
for name,entry in pairs(bound.models) do
    local eligible=not entry.overlayOnly
        and (entry.material:match("^vsc_f16_aircraft_%x+$") or entry.material:match("^vsc_f16_surface_%x+$"))
    assert(registered["Base."..name]==(eligible and entry.material or nil),name)
end
print("PASS F-16 isometric binding and Java material registration")

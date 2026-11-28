require "F16/EscapeDefinition"
require "F16/EscapeVisual"
require "F16/EjectionSafety"
require "VSC/Separations"
local D=F16.EscapeDefinition
require "F16/CargoDefinition"
F16.CargoDefinition.bindEscape(D)
local function released(v,part)
 if part:getId()=='SeatFrontLeft' then part:getModData().f16SeatEjected=true end
 v:transmitPartModData(part);F16.EscapeVisual.init(v);F16.EjectionSafety.source(v)
end
D.profiles['Base.VSCF16EscapeSeat'].onReleased=released
D.profiles['Base.VSCF16EscapeSeat'].visual=F16.EjectionSafety.visual
D.profiles['Base.VSCF16ReleasedCanopy'].onReleased=released
require 'F16/JettisonDefinition'
for key,profile in pairs(F16.JettisonDefinition.profiles)do D.profiles[key]=profile end
local stations={{id=3,part='VSCF16Store3_1',variant='left'},{id=7,part='VSCF16Store7_1',variant='right'},
 {id=4,part='VSCF16Store4_1',seat=1},{id=5,part='VSCF16Store5_1'},{id=6,part='VSCF16Store6_1',seat=2,variant='right'}}
local known={};for _,station in ipairs(stations)do known[station.part]=station;station.types=F16.JettisonDefinition.maps[station.part]end
for part,types in pairs(F16.JettisonDefinition.maps)do if not known[part]then stations[#stations+1]={id=part,part=part,types=types}end end
table.sort(stations,function(a,b)return a.part<b.part end)
F16.Escape=VSC.Separations.new{script='Base.VSCF16Block40',profiles=D.profiles,types=D.types,
 seat={part='SeatFrontLeft',profile='Base.VSCF16EscapeSeat'},canopy={part='VSCF16Canopy',profile='Base.VSCF16ReleasedCanopy',impulse=6},
 stations=stations}
return F16.Escape

require "VSC/ModelVisibility"
require "VSC/Countermeasures"
F16=F16 or {}
-- Provisional loadout and emitter points in chassis metres; no claim of a complete ALE installation.
F16.Countermeasures=VSC.Countermeasures.new{script='Base.VSCF16Block40',item='Base.VSCIRFlareCassette',cooldownMs=350,
 dispensers={
  {part='VSCF16FlaresLeft',point={x=.62,y=-.35,z=-2.1},velocity={x=6,y=-8,z=-3}},
  {part='VSCF16FlaresRight',point={x=-.62,y=-.35,z=-2.1},velocity={x=-6,y=-8,z=-3}},
 }}
function F16.Countermeasures.init(v,p)
 VSC.ModelVisibility.all(p,p:getInventoryItem()~=nil)
end
local create=F16.Countermeasures.create
function F16.Countermeasures.create(v,p)create(v,p);F16.Countermeasures.init(v,p)end
return F16.Countermeasures

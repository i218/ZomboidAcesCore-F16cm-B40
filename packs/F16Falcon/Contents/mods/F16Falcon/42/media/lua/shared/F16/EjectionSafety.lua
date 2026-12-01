require 'VSC/ModelVisibility'
F16=F16 or {};F16.EjectionSafety={}
local E=F16.EjectionSafety
function E.source(v)
 local part=v:getPartById('VSCEjectionSafety');local seat=v:getPartById('SeatFrontLeft')
 if part then VSC.ModelVisibility.set(part,'safe',seat and seat:getInventoryItem()~=nil)end
end
function E.visual(v,s)
 local part=v:getPartById('VSCEjectionSafety');if not part then return end
 local attached=not s or s.phase=='attached'
 -- The pin pulls out during the existing launch animation, never delaying escape.
 local age=s and s.age or 0
 VSC.ModelVisibility.set(part,'safe',attached)
 VSC.ModelVisibility.set(part,'pull',not attached and age<.12)
 VSC.ModelVisibility.set(part,'clear',not attached and age>=.12 and age<.26)
end
return E

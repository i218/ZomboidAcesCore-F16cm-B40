require "VSC/PartVisuals"
require "F16/EjectionSafety"
F16=F16 or {};F16.EscapeVisual=VSC.PartVisuals.new{script='Base.VSCF16Block40',source='SeatFrontLeft',target='VSCEjectionSeatVisual',seat=0,removedKey='f16SeatEjected'}
local update=F16.EscapeVisual.update
function F16.EscapeVisual.update(v,force)update(v,force);F16.EjectionSafety.source(v)end
local uninstall=F16.EscapeVisual.seatUninstall
function F16.EscapeVisual.seatUninstall(v,part,person)
 return F16.Cargo and F16.Cargo.canRemove(v,part) and uninstall(v,part,person) or false
end
return F16.EscapeVisual

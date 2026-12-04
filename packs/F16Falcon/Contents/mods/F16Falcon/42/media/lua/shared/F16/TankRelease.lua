require "F16/Stores"
require "F16/Escape"
require "VSC/Mass"
F16.TankRelease={release=F16.Escape.release,request=F16.Escape.requestRelease}
local R,D=F16.TankRelease,F16.EscapeDefinition
function R.refresh(v)F16.PassengerPods.sync(v);F16.Stores.visible(v,true);VSC.Mass.sync(v)end
for _,profile in pairs(D.profiles)do
 if profile.kind=='tank' or profile.kind=='pod' or profile.kind=='cargo' or profile.kind=='store' then profile.onReleased=function(v,part)
  part:getModData().f16StoreCreated=true;v:transmitPartModData(part);R.refresh(v)
 end end
end
return R

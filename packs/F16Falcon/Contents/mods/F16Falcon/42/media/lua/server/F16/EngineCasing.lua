require "VSC/EngineShield"
require "VSC/ShieldAuthority"
require "VSC/CoreEvents"
require "VSC/AircraftIndex"
F16=F16 or {};F16.EngineCasing={vehicles=setmetatable({},{__mode="k"})}
local C=F16.EngineCasing
function C.init(v,part)
    if isClient() or v:getScriptName()~="Base.VSCF16Block40" then return end
    part=v:getPartById('EngineDoor');if not part then return end
    local md=part:getModData()
    -- Fixed skin needs a real installed item: condition=100 alone is not armour.
    if not md.f16CasingInitialized then
        if not part:getInventoryItem()then
            local item=instanceItem('Base.VSCF16EngineCasing');if not item then return end
            local condition=part:getCondition();if condition<0 then condition=100 end
            part:setInventoryItem(item);part:setCondition(condition)
            v:transmitPartItem(part);v:transmitPartCondition(part)
        end
        md.f16CasingInitialized=true;v:transmitPartModData(part)
    end
    C.vehicles[v]=true;VSC.ShieldAuthority.watch(v)
end
function C.scan()
    if isClient()then return end
    local now=getTimestampMs();if C.next and now>=C.next-500 and now<C.next then return end;C.next=now+500
    for _,v in ipairs(VSC.AircraftScan.list())do
        if v:getScriptName()=='Base.VSCF16Block40'and not C.vehicles[v]then C.init(v)end
    end
end
VSC.CoreEvents.add('OnTick','F16/EngineCasing',C.scan)

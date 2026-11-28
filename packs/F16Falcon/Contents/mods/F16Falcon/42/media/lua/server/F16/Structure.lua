require "VSC/EngineShield"
require "VSC/ShieldAuthority"
require "VSC/Registry"
require "VSC/WorldSpawnZones"
F16=F16 or {};F16.Structure={vehicles=setmetatable({},{__mode="k"})}
local S=F16.Structure
local types={VSCF16Tailhook='Base.VSCF16Tailhook',VSCF16TankCasing='Base.VSCF16TankCasing',VSCF16Radome='Base.VSCF16Radome',VSCF16Radar='Base.VSCF16Radar'}
function S.init(v,part)
    if isClient() or v:getScriptName()~='Base.VSCF16Block40' then return end
    S.vehicles[v]=true;VSC.ShieldAuthority.watch(v);local data=part:getModData()
    if part:getId()=='VSCF16TankCasing' and data.f16StructureInitialized and not part:getInventoryItem() then
        local item=instanceItem(types[part:getId()])
        if item then part:setInventoryItem(item);part:setCondition(0);v:transmitPartItem(part);v:transmitPartCondition(part) end
    end
    if not data.f16StructureInitialized then
        if part:getId()=='VSCF16Tailhook' then
            if data.f16FactoryTailhook==nil then
                -- Additive maps do not turn Knox into a replacement world.
                local knox=VSC.WorldSpawnZones.hasBaseWorld({mapGuard={directory='Muldraugh, KY'}})
                data.f16FactoryTailhook=knox~=false or ZombRand(2)==0
            end
            if not data.f16FactoryTailhook then
                data.f16StructureInitialized=true;v:transmitPartModData(part)
                return
            end
        end
        if not part:getInventoryItem() then
            local item=instanceItem(types[part:getId()]);if not item then return end
            -- New fixed equipment belongs to the existing empty-airframe baseline.
            local engine=v:getPartById('Engine');local mass=engine and engine:getModData().VSCMass
            if mass then mass.baselinePartsKg=mass.baselinePartsKg+item:getWeight();v:transmitPartModData(engine) end
            part:setInventoryItem(item);part:setCondition(100);v:transmitPartItem(part);v:transmitPartCondition(part)
        end
        data.f16StructureInitialized=true;v:transmitPartModData(part)
    end
    VSC.EngineShield.guardFuel(v,VSC.Registry.get(v))
end

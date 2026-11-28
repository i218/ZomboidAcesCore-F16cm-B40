-- F-16 equipment and spawn load. Native inventory owns magazine loading,
-- transfers and persistence. Shared cannon simulation belongs to Core.
F16=F16 or {}
F16.Gun={capacity=511}
local G=F16.Gun
function G.access(v,p,chr)
    if not chr or chr:getVehicle() or math.abs(v:getCurrentSpeedKmHour())>.5 then return false end
    -- Native areas use XY only. Reject access from unrelated floors too.
    if math.abs(chr:getZ()-v:getZ())>1.1 then return false end
    -- Ammunition drum access is on the lower starboard fuselage by the intake,
    -- not the gun muzzle, the roof, or the whole span of either wing.
    return v:isInArea('VSCF16AmmoService',chr)
end
function G.create(v,p)
    if isClient() or p:getModData().VSCGunCreated then return end
    if not p:getInventoryItem() then
        local item=instanceItem('Base.VSCF16M61A1');if not item then return end
        p:setInventoryItem(item);p:setCondition(100);v:transmitPartItem(p);v:transmitPartCondition(p)
    end
    p:getModData().VSCGunCreated=true;v:transmitPartModData(p)
end
local function belt(low,high)
    local item=instanceItem('Base.VSC20Belt');if not item then return end
    item:setCurrentAmmoCount(ZombRand(low,high+1));return item
end
function G.spareSquare(v)
    local point=v:getWorldPos(2.6,0,1,Vector3f.new())
    local cell=getCell()
    local square=cell and cell:getGridSquare(math.floor(point:x()),math.floor(point:y()),math.floor(v:getZ()))
    if square and square:TreatAsSolidFloor() and not square:isWaterSquare() then return square end
end
-- Fixed drum housing: native fixing recipes need an installed inventory item.
-- Migration never refills ammunition or repairs the existing part.
function G.initAmmo(v,p)
    if isClient() or p:getInventoryItem() then return end
    local item=instanceItem('Base.VSCF16AmmoBox');if not item then return end
    local condition=p:getCondition()
    local engine=v:getPartById('Engine');local mass=engine and engine:getModData().VSCMass
    if mass then mass.baselinePartsKg=mass.baselinePartsKg+item:getWeight();v:transmitPartModData(engine) end
    p:setInventoryItem(item);p:setCondition(condition)
    v:transmitPartItem(p);v:transmitPartCondition(p)
end
function G.createAmmo(v,p)
    if not isClient() and not p:getModData().VSCGunAmmoCreated and not p:getInventoryItem()
        and not (VSC and VSC.VehicleKeys and VSC.VehicleKeys.pending) then p:setCondition(100) end
    G.initAmmo(v,p)
    if isClient() or p:getModData().VSCGunAmmoCreated then return end
    -- Recreation transfers original cargo, including an emptied magazine.
    if VSC and VSC.VehicleKeys and VSC.VehicleKeys.pending then return end
    local c=p:getItemContainer();if not c then return end
    if c:getItems():isEmpty() then
        local loaded=belt(0,math.floor(G.capacity*.45));if not loaded then return end
        c:AddItem(loaded)
        local square=ZombRand(100)<25 and G.spareSquare(v)
        if square then
            local spare=belt(math.ceil(G.capacity*.70),math.floor(G.capacity*.80))
            local box=instanceItem('Base.Bag_AmmoBox')
            if spare and box then
                -- This native box alone is enlarged to fit an aircraft belt.
                box:setCapacity(40);box:getInventory():setCapacity(40)
                box:getInventory():AddItem(spare)
                square:AddWorldInventoryItem(box,.5,.5,0)
            end
        end
    end
    p:getModData().VSCGunAmmoCreated=true;v:transmitPartModData(p)
end
return G

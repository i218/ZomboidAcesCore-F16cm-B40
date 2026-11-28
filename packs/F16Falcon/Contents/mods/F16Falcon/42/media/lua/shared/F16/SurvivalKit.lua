-- Aircraft-specific provisioning. Actual inventory follows the existing cargo
-- transfer/recovery service; no refill timers and no client-side spawning.
require "F16/SurvivalManual"
require "VSC/CargoStores"
F16=F16 or {}
F16.SurvivalKit={}
local K=F16.SurvivalKit
K.medical={
 {'Base.AlcoholBandage',4}, {'Base.Bandage',4}, {'Base.Bandaid',4},
 {'Base.AlcoholWipes',1}, {'Base.Disinfectant',1},
 {'Base.Tweezers',1}, {'Base.SutureNeedle',2}, {'Base.SutureNeedleHolder',1},
 {'Base.ScissorsBluntMedical',1}, {'Base.Gloves_Surgical',1},
 {'Base.Pills',1}, {'Base.Antibiotics',1},
}
K.supplies={
 {'Base.CompassDirectional',1}, {'Base.Multitool',1}, {'Base.Mirror',1},
 {'Base.Whistle',1}, {'Base.Matches',1}, {'Base.Battery',1},
 {'Base.WalkieTalkie5',1}, {'Base.Plasticbag',1}, {'Base.Splint',1},
 {'Base.VSCF16SurvivalManual',1},
}
local function container(item)
 local c=assert(item:getInventory(),'survival container unavailable')
 c:setExplored(true) -- Never roll the stock random first-aid/bag distribution.
 return c
end
local function add(c,kind)
 local item=assert(instanceItem(kind),'survival item unavailable: '..kind)
 assert(c:AddItem(item),'survival item insertion failed: '..kind)
 return item
end
local function fill(c,list)
 for _,entry in ipairs(list)do for n=1,entry[2]do
  local item=add(c,entry[1])
  if entry[1]=='Base.Plasticbag' then container(item) end
  if entry[1]=='Base.WalkieTalkie5' then
   local device=item:getDeviceData();device:setHasBattery(true);device:setPower(1);device:setIsTurnedOn(false)
  end
 end end
end
function K.create()
 local bag=assert(instanceItem('Base.Bag_Satchel_Military'))
 bag:setName(getText('UI_F16_SurvivalKit'));bag:setCustomName(true)
 local c=container(bag)
 local medical=add(c,'Base.FirstAidKit');local meds=container(medical)
 fill(meds,K.medical)
 assert(meds:getCapacityWeight()<=meds:getCapacity(),'first-aid kit over capacity')
 fill(c,K.supplies)
 local water=add(c,'Base.WaterBottle'):getFluidContainer()
 water:Empty(true);water:addFluid(Fluid.Water,1)
 assert(math.abs(water:getAmount()-1)<.001 and water:isPureFluid(Fluid.Water)
     and not water:isTainted() and not water:isPoisonous(),'survival water failed drinking-water validation')
 assert(c:getCapacityWeight()<=c:getCapacity(),'survival bag over capacity')
 return bag
end
function K.access(v,part,chr)
 if not chr then return false end
 local seat=v:getPartById('SeatFrontLeft')
 if not seat or not seat:getInventoryItem() then return false end
 if chr:getVehicle()==v then return v:getSeat(chr)==0 end
 if chr:getVehicle() or math.abs(v:getCurrentSpeedKmHour())>.5 or math.abs(chr:getZ()-v:getZ())>1.1 then return false end
 local canopy=v:getPartById('VSCF16Canopy')
 local open=not canopy or not canopy:getInventoryItem() or canopy:getDoor() and canopy:getDoor():isOpen()
 return open and v:isInArea('SeatFrontLeft',chr) or false
end
function K.ensure(v,part)
 if isClient() or v:getScriptName()~='Base.VSCF16Block40' then return end
 local hold=v:getPartById('VSCF16SurvivalHold');local c=hold and hold:getItemContainer()
 if not c then return end -- Never publish supplies onto a native passenger seat.
 local old=part:getItemContainer()
 if old and old~=c and not old:getItems():isEmpty() then
  -- Move the original objects, including looted/partly-used bags. Never regenerate.
  if not VSC.CargoStores.transfer(old,c) then return end
  v:transmitPartModData(hold)
 end
 part:setContainerCapacity(0);if old then old:setCapacity(0)end
 local data=part:getModData()
 if data.f16SurvivalProvisioned then return end
 local seat=part:getInventoryItem()
 if not seat or seat:getFullType()~='Base.VSCF16EjectionSeat' then return end
 local ok,bag=pcall(K.create)
 if not ok then print('[F16] Survival kit not provisioned: '..tostring(bag));return end
 hold:setContainerCapacity(15);c:setCapacity(15);c:setExplored(true)
 if not c:AddItem(bag) then return end
 data.f16SurvivalProvisioned=true
 if isServer() then sendAddItemToContainer(c,bag) end
 v:transmitPartModData(part);v:transmitPartModData(hold)
end
function K.init(v)
 local seat=v:getPartById('SeatFrontLeft');if seat then K.ensure(v,seat)end
end
return K

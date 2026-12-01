require "F16/LoadoutDefinition"
F16.CargoDefinition={items={["Base.VSCF16CargoFactory300"]={["litres"]=1136,["capacity"]=426,["unitsPerLitre"]=0.5,["homemade"]=false,["gallons"]=300,["mass"]=121.7694,["donor"]="Base.VSCF16StoreTank300",["recoveryItem"]="Base.VSCF16CargoFactory300Recovered"},["Base.VSCF16CargoDIY300"]={["litres"]=1136,["capacity"]=255,["unitsPerLitre"]=0.5,["homemade"]=true,["gallons"]=300,["mass"]=137.2117,["recoveryItem"]="Base.VSCF16CargoDIY300Recovered"},["Base.VSCF16CargoFactory370"]={["litres"]=1401,["capacity"]=525,["unitsPerLitre"]=0.5,["homemade"]=false,["gallons"]=370,["mass"]=252.8575,["donor"]="Base.VSCF16StoreTank370",["recoveryItem"]="Base.VSCF16CargoFactory370Recovered"},["Base.VSCF16CargoDIY370"]={["litres"]=1401,["capacity"]=315,["unitsPerLitre"]=0.5,["homemade"]=true,["gallons"]=370,["mass"]=301.0719,["recoveryItem"]="Base.VSCF16CargoDIY370Recovered"},["Base.VSCF16CargoFactory600"]={["litres"]=2271,["capacity"]=851,["unitsPerLitre"]=0.5,["homemade"]=false,["gallons"]=600,["mass"]=218.3845,["donor"]="Base.VSCF16StoreTank600",["recoveryItem"]="Base.VSCF16CargoFactory600Recovered"},["Base.VSCF16CargoDIY600"]={["litres"]=2271,["capacity"]=510,["unitsPerLitre"]=0.5,["homemade"]=true,["gallons"]=600,["mass"]=257.9806,["recoveryItem"]="Base.VSCF16CargoDIY600Recovered"},["Base.VSCF16CargoFactory300Recovered"]={["litres"]=1136,["capacity"]=426,["unitsPerLitre"]=0.5,["homemade"]=false,["gallons"]=300,["mass"]=121.7694,["recoveryItem"]="Base.VSCF16CargoFactory300Recovered"},["Base.VSCF16CargoDIY300Recovered"]={["litres"]=1136,["capacity"]=255,["unitsPerLitre"]=0.5,["homemade"]=true,["gallons"]=300,["mass"]=137.2117,["recoveryItem"]="Base.VSCF16CargoDIY300Recovered"},["Base.VSCF16CargoFactory370Recovered"]={["litres"]=1401,["capacity"]=525,["unitsPerLitre"]=0.5,["homemade"]=false,["gallons"]=370,["mass"]=252.8575,["recoveryItem"]="Base.VSCF16CargoFactory370Recovered"},["Base.VSCF16CargoDIY370Recovered"]={["litres"]=1401,["capacity"]=315,["unitsPerLitre"]=0.5,["homemade"]=true,["gallons"]=370,["mass"]=301.0719,["recoveryItem"]="Base.VSCF16CargoDIY370Recovered"},["Base.VSCF16CargoFactory600Recovered"]={["litres"]=2271,["capacity"]=851,["unitsPerLitre"]=0.5,["homemade"]=false,["gallons"]=600,["mass"]=218.3845,["recoveryItem"]="Base.VSCF16CargoFactory600Recovered"},["Base.VSCF16CargoDIY600Recovered"]={["litres"]=2271,["capacity"]=510,["unitsPerLitre"]=0.5,["homemade"]=true,["gallons"]=600,["mass"]=257.9806,["recoveryItem"]="Base.VSCF16CargoDIY600Recovered"},["Base.VSCF16StoreMXU648"]={["litres"]=135,["capacity"]=67,["unitsPerLitre"]=0.5,["homemade"]=false,["mass"]=47.174,["recoveryItem"]="Base.VSCF16StoreMXU648Recovered"},["Base.VSCF16StoreMXU648Recovered"]={["litres"]=135,["capacity"]=67,["unitsPerLitre"]=0.5,["homemade"]=false,["mass"]=47.174,["recoveryItem"]="Base.VSCF16StoreMXU648Recovered"}},bindings={["VSCF16Store3_1"]="VSCF16CargoOuterLeft",["VSCF16Store7_1"]="VSCF16CargoOuterRight",["VSCF16Store4_1"]="VSCF16CargoLeft",["VSCF16Store5_1"]="VSCF16CargoCentre",["VSCF16Store6_1"]="VSCF16CargoRight"}}
local D=F16.LoadoutDefinition
local function clone(v)if type(v)~='table'then return v end;local r={};for k,x in pairs(v)do r[k]=clone(x)end;return r end
for kind,spec in pairs(F16.CargoDefinition.items)do
 local id=kind:sub(6);local old=D.items[id];D.items[id]={mass=spec.mass,name=old and old.name or id,cargo=true}
 for _,station in ipairs(D.stations)do
  local source
  for _,entry in ipairs(station.variants)do if spec.gallons and not entry.homemade and entry.gallons==spec.gallons then source=entry;break end end
  if source then
   local variant=clone(source);variant.key=id;variant.gallons=nil;variant.homemade=true;variant.cargo=true
   variant.components[1].item=id;station.variants[#station.variants+1]=variant
   local part=D.parts[station.stores[1]];part.items[#part.items+1]=kind
  end
 end
end
-- Original MXU geometry and station layout, including the belly station.
for _,station in ipairs(D.stations)do
 local source
 for _,variant in ipairs(station.variants)do if variant.components[1].item=='VSCF16StoreMXU648'then source=variant;break end end
 if source then
  source.cargo=true
  local variant=clone(source);variant.key='MXU648Recovered';variant.homemade=true;variant.cargo=true
  variant.components[1].item='VSCF16StoreMXU648Recovered';station.variants[#station.variants+1]=variant
  local part=D.parts[station.stores[1]];part.items[#part.items+1]='Base.VSCF16StoreMXU648Recovered'
 end
end
-- Seat provisions use the same real-item transfer/recovery as cargo tanks.
-- Add after loadout variants: a seat is not an underwing store.
for _,kind in ipairs({'Base.VSCF16EjectionSeat','Base.VSCF16EjectionSeatRecovered'})do
 F16.CargoDefinition.items[kind]={capacity=15,litres=15,mass=15,homemade=false,recoveryItem='Base.VSCF16EjectionSeatRecovered'}
end
F16.CargoDefinition.bindings.SeatFrontLeft='VSCF16SurvivalHold'
function F16.CargoDefinition.bindEscape(definition)
 local profiles={["5"]={["script"]="Base.VSCF16ReleasedMXU648",["mass"]=47.174,["clearance"]=0.4,["drag"]=0.6,["buoyant"]=true,["radius"]=3,["models"]={"VSC_F16DetachedMXU648"},["centre"]={0.0,-1.117167425,0.019999999999999907},["kind"]="cargo",["recoverAsItem"]=true},["3"]={["script"]="Base.VSCF16ReleasedMXU648",["mass"]=47.174,["clearance"]=0.4,["drag"]=0.6,["buoyant"]=true,["radius"]=3,["models"]={"VSC_F16DetachedMXU648"},["centre"]={2.872,-0.49,-0.6200000000000001},["kind"]="cargo",["recoverAsItem"]=true},["7"]={["script"]="Base.VSCF16ReleasedMXU648",["mass"]=47.174,["clearance"]=0.4,["drag"]=0.6,["buoyant"]=true,["radius"]=3,["models"]={"VSC_F16DetachedMXU648"},["centre"]={-2.872,-0.49,-0.6200000000000001},["kind"]="cargo",["recoverAsItem"]=true}}
 for station,profile in pairs(profiles)do definition.profiles['MXU648:'..station]=profile end
 VSC.DetachedBodies.register(profiles['5'])
 local spec={script='MXU648:5',left={script='MXU648:3'},right={script='MXU648:7'}}
 definition.types['Base.VSCF16StoreMXU648']=spec
 definition.types['Base.VSCF16StoreMXU648Recovered']=definition.types['Base.VSCF16StoreMXU648']
 for kind,spec in pairs(F16.CargoDefinition.items)do if spec.gallons then definition.types[kind]=definition.types['Base.VSCF16StoreTank'..spec.gallons]end end
end
return F16.CargoDefinition

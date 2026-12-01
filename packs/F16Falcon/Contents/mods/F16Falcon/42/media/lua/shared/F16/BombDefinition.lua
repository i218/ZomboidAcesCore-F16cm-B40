require 'VSC/Weapons/BombBodies'
F16=F16 or {}
-- Generated from measured mounted meshes; game-scaled effects.
F16.BombDefinition={["cooldownMs"]=500,["types"]={["Base.VSCF16StoreMK82"]={["label"]="Mk 82",["projectile"]="Base.VSCF16BombMK82",["radius"]=8,["damage"]=100,["drag"]=0.015,["ejectSpeed"]=1.5,["armSeconds"]=0.8,["lifeSeconds"]=180},["Base.VSCF16StoreMK82AIR"]={["label"]="Mk 82AIR",["projectile"]="Base.VSCF16BombMK82AIR",["radius"]=8,["damage"]=100,["drag"]=0.015,["ejectSpeed"]=1.5,["armSeconds"]=0.8,["lifeSeconds"]=3600,["retardSeconds"]=0.7,["retardDrag"]=0.65},["Base.VSCF16StoreMK83"]={["label"]="Mk 83",["projectile"]="Base.VSCF16BombMK83",["radius"]=11,["damage"]=130,["drag"]=0.015,["ejectSpeed"]=1.5,["armSeconds"]=0.8,["lifeSeconds"]=180},["Base.VSCF16StoreMK84"]={["label"]="Mk 84",["projectile"]="Base.VSCF16BombMK84",["radius"]=14,["damage"]=170,["drag"]=0.015,["ejectSpeed"]=1.5,["armSeconds"]=0.8,["lifeSeconds"]=180},["Base.VSCF16StoreCBU105"]={["label"]="CBU-105",["projectile"]="Base.VSCF16BombCBU105",["radius"]=18,["damage"]=0,["drag"]=0.015,["ejectSpeed"]=1.5,["armSeconds"]=0.8,["lifeSeconds"]=180,["cluster"]={["height"]=30,["radius"]=18,["searchRadius"]=6,["delay"]=1.2,["damage"]=70,["hitsPerTarget"]=4}},["Base.VSCF16Store1xMK82"]={["label"]="Mk 82",["projectile"]="Base.VSCF16BombMK82",["radius"]=8,["damage"]=100,["drag"]=0.015,["ejectSpeed"]=1.5,["armSeconds"]=0.8,["lifeSeconds"]=180,["group"]="Base.VSCF16StoreMK82"}},["order"]={"Base.VSCF16StoreMK82","Base.VSCF16StoreMK82AIR","Base.VSCF16StoreMK83","Base.VSCF16StoreMK84","Base.VSCF16StoreCBU105"},["stations"]={{["part"]="VSCF16Store3_1",["side"]="left",["pylon"]="VSCF16Pylon3",["points"]={["Base.VSCF16StoreMK82"]={["x"]=3.129,["y"]=-0.45362,["z"]=-0.280274},["Base.VSCF16Store1xMK82"]={["x"]=2.879,["y"]=-0.378241,["z"]=-0.356446},["Base.VSCF16StoreMK82AIR"]={["x"]=3.129,["y"]=-0.380737,["z"]=-0.881971},["Base.VSCF16StoreMK83"]={["x"]=3.179,["y"]=-0.705481,["z"]=-0.730319},["Base.VSCF16StoreMK84"]={["x"]=2.879,["y"]=-0.406801,["z"]=-0.549217},["Base.VSCF16StoreCBU105"]={["x"]=3.178138,["y"]=-0.699269,["z"]=-0.328358}}},{["part"]="VSCF16Store3_2",["side"]="left",["pylon"]="VSCF16Pylon3",["points"]={["Base.VSCF16StoreMK82"]={["x"]=2.879,["y"]=-0.77628,["z"]=-0.302443},["Base.VSCF16StoreMK82AIR"]={["x"]=2.879,["y"]=-0.643992,["z"]=-0.904271},["Base.VSCF16StoreMK83"]={["x"]=2.579,["y"]=-0.705481,["z"]=-0.730319},["Base.VSCF16StoreCBU105"]={["x"]=2.578138,["y"]=-0.699269,["z"]=-0.328358}}},{["part"]="VSCF16Store3_3",["side"]="left",["pylon"]="VSCF16Pylon3",["points"]={["Base.VSCF16StoreMK82"]={["x"]=2.629,["y"]=-0.45362,["z"]=-0.280274},["Base.VSCF16StoreMK82AIR"]={["x"]=2.629,["y"]=-0.380737,["z"]=-0.882194}}},{["part"]="VSCF16Store7_1",["side"]="right",["pylon"]="VSCF16Pylon7",["points"]={["Base.VSCF16StoreMK82"]={["x"]=-2.629,["y"]=-0.45362,["z"]=-0.280274},["Base.VSCF16Store1xMK82"]={["x"]=-2.879,["y"]=-0.378241,["z"]=-0.356446},["Base.VSCF16StoreMK82AIR"]={["x"]=-2.629,["y"]=-0.380737,["z"]=-0.881971},["Base.VSCF16StoreMK83"]={["x"]=-2.579,["y"]=-0.705481,["z"]=-0.730319},["Base.VSCF16StoreMK84"]={["x"]=-2.879,["y"]=-0.406801,["z"]=-0.549217},["Base.VSCF16StoreCBU105"]={["x"]=-2.579862,["y"]=-0.699269,["z"]=-0.328358}}},{["part"]="VSCF16Store7_2",["side"]="right",["pylon"]="VSCF16Pylon7",["points"]={["Base.VSCF16StoreMK82"]={["x"]=-2.879,["y"]=-0.77628,["z"]=-0.302443},["Base.VSCF16StoreMK82AIR"]={["x"]=-2.879,["y"]=-0.643992,["z"]=-0.904271},["Base.VSCF16StoreMK83"]={["x"]=-3.179,["y"]=-0.705481,["z"]=-0.730319},["Base.VSCF16StoreCBU105"]={["x"]=-3.179862,["y"]=-0.699269,["z"]=-0.328358}}},{["part"]="VSCF16Store7_3",["side"]="right",["pylon"]="VSCF16Pylon7",["points"]={["Base.VSCF16StoreMK82"]={["x"]=-3.129,["y"]=-0.45362,["z"]=-0.280274},["Base.VSCF16StoreMK82AIR"]={["x"]=-3.129,["y"]=-0.380737,["z"]=-0.882194}}},{["part"]="VSCF16Store4_1",["side"]="left",["pylon"]="VSCTankPylonL",["points"]={["Base.VSCF16StoreMK82"]={["x"]=1.88,["y"]=-0.45162,["z"]=0.295726},["Base.VSCF16StoreMK82AIR"]={["x"]=1.88,["y"]=-0.378737,["z"]=-0.305971},["Base.VSCF16StoreMK83"]={["x"]=1.93,["y"]=-0.709481,["z"]=-0.130319},["Base.VSCF16StoreMK84"]={["x"]=1.63,["y"]=-0.418335,["z"]=-0.059408},["Base.VSCF16StoreCBU105"]={["x"]=1.929138,["y"]=-0.693269,["z"]=0.221642}}},{["part"]="VSCF16Store4_2",["side"]="left",["pylon"]="VSCTankPylonL",["points"]={["Base.VSCF16StoreMK82"]={["x"]=1.63,["y"]=-0.77428,["z"]=0.273557},["Base.VSCF16StoreMK82AIR"]={["x"]=1.63,["y"]=-0.641992,["z"]=-0.328271},["Base.VSCF16StoreMK83"]={["x"]=1.33,["y"]=-0.709481,["z"]=-0.130319},["Base.VSCF16StoreCBU105"]={["x"]=1.329138,["y"]=-0.693269,["z"]=0.221642}}},{["part"]="VSCF16Store4_3",["side"]="left",["pylon"]="VSCTankPylonL",["points"]={["Base.VSCF16StoreMK82"]={["x"]=1.38,["y"]=-0.45162,["z"]=0.295726},["Base.VSCF16StoreMK82AIR"]={["x"]=1.38,["y"]=-0.378737,["z"]=-0.306194}}},{["part"]="VSCF16Store6_1",["side"]="right",["pylon"]="VSCTankPylonR",["points"]={["Base.VSCF16StoreMK82"]={["x"]=-1.38,["y"]=-0.45162,["z"]=0.295726},["Base.VSCF16StoreMK82AIR"]={["x"]=-1.38,["y"]=-0.378737,["z"]=-0.305971},["Base.VSCF16StoreMK83"]={["x"]=-1.33,["y"]=-0.709481,["z"]=-0.130319},["Base.VSCF16StoreMK84"]={["x"]=-1.63,["y"]=-0.418335,["z"]=-0.059408},["Base.VSCF16StoreCBU105"]={["x"]=-1.330862,["y"]=-0.693269,["z"]=0.221642}}},{["part"]="VSCF16Store6_2",["side"]="right",["pylon"]="VSCTankPylonR",["points"]={["Base.VSCF16StoreMK82"]={["x"]=-1.63,["y"]=-0.77428,["z"]=0.273557},["Base.VSCF16StoreMK82AIR"]={["x"]=-1.63,["y"]=-0.641992,["z"]=-0.328271},["Base.VSCF16StoreMK83"]={["x"]=-1.93,["y"]=-0.709481,["z"]=-0.130319},["Base.VSCF16StoreCBU105"]={["x"]=-1.930862,["y"]=-0.693269,["z"]=0.221642}}},{["part"]="VSCF16Store6_3",["side"]="right",["pylon"]="VSCTankPylonR",["points"]={["Base.VSCF16StoreMK82"]={["x"]=-1.88,["y"]=-0.45162,["z"]=0.295726},["Base.VSCF16StoreMK82AIR"]={["x"]=-1.88,["y"]=-0.378737,["z"]=-0.306194}}}}}
require 'F16/JettisonDefinition'
local bombs=F16.BombDefinition
local cluster='Base.VSCF16StoreCBU87'
local b617='Base.VSCF16StoreB617'
local b6112='Base.VSCF16StoreB6112'
local gbu31='Base.VSCF16StoreGBU31'
local gbu54='Base.VSCF16StoreGBU54'
bombs.types[cluster]={label='CBU-87',projectile='Base.VSCF16BombCBU87',radius=15,damage=0,
 drag=.015,ejectSpeed=1.5,armSeconds=.8,lifeSeconds=180,
 cluster={height=18,radius=15,delay=.65,damage=45,blastRadius=4,ignites=true}}
bombs.types[b617]={label='B61-7',inert=true}
bombs.types[b6112]={label='B61-12',inert=true}
bombs.types[gbu31]={label='GBU-31 JDAM',projectile='Base.VSCF16BombGBU31',guided=true,
 radius=14,damage=170,drag=.015,ejectSpeed=1.5,armSeconds=.2,lifeSeconds=600}
bombs.types[gbu54]={label='GBU-54 LJDAM',projectile='Base.VSCF16BombGBU54',guided=true,
 radius=8,damage=100,drag=.015,ejectSpeed=1.5,armSeconds=.2,lifeSeconds=600}
local centre={part='VSCF16Store5_1',pylon='VSCF16Pylon5',side='center',points={}}
bombs.stations[#bombs.stations+1]=centre
for _,item in ipairs({cluster,gbu31,gbu54,b617,b6112})do
 bombs.order[#bombs.order+1]=item
 for _,station in ipairs(bombs.stations)do
  local profile=F16.JettisonDefinition.profiles[station.part..':'..string.sub(item,6)]
  if profile then
   local offset=profile.centre
   station.points[item]=VSC.Math.v(offset[1],offset[2],offset[3])
   if bombs.types[item].inert then profile.settleOnSurface=true end
  end
 end
end
for _,item in ipairs(bombs.order)do
 local config=bombs.types[item]
 if config.projectile then VSC.BombBodies.register(config.projectile)end
 if not config.cluster and not config.inert then config.ignites=true end
end
bombs.types['Base.VSCF16Store1xMK82'].ignites=true
return F16.BombDefinition

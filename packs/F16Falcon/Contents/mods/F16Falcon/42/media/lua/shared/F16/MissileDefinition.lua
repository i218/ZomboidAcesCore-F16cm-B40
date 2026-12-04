require 'VSC/Weapons/MissileBodies'
F16=F16 or {}
-- Deliberately game-scaled handling, not real AIM-9 guidance/performance data.
F16.MissileDefinition={range=2500,acquireCone=.30,seekerCone=.70,lockSeconds=1.2,cooldownMs=800,
 launchSpeed=45,dropSeconds=.12,burnSeconds=4,acceleration=100,speed=420,coastDrag=4,turnRate=1.8,
 lifeSeconds=14,hitRadius=4,flareAttraction=5,damage=85,
 types={['Base.VSCF16StoreAIM9L']={projectile='Base.VSCF16AIM9L'},
  ['Base.VSCF16StoreAIM9M']={projectile='Base.VSCF16AIM9M'},['Base.VSCF16StoreAIM9X']={projectile='Base.VSCF16AIM9X'}},
 -- Measured centres of the existing underwing meshes, in aircraft-local metres.
 stations={
  {part='VSCF16Store1_1',side='left',point={x=4.864992,y=.015201,z=-1.162020}},
  {part='VSCF16Store9_1',side='right',point={x=-4.865009,y=.015180,z=-1.162021}},
  {part='VSCF16Store2_1',side='left',point={x=3.699991,y=-.304803,z=-1.077021}},
  {part='VSCF16Store8_1',side='right',point={x=-3.700009,y=-.304803,z=-1.077021}},
  {part='VSCF16Store3_1',side='left',point={x=2.879992,y=-.321213,z=-.302596}},
  {part='VSCF16Store7_1',side='right',point={x=-2.880008,y=-.321213,z=-.302596}},
 }}
for _,s in ipairs(F16.MissileDefinition.stations)do s.pylon='VSCF16Pylon'..s.part:match('Store(%d+)_')end
-- Game-scaled AMRAAM handling. The same aircraft radar supplies initial track
-- and midcourse updates; the missile's active seeker operates independently.
local radar={guidance='activeRadar',range=9000,acquireCone=.45,seekerCone=.9,lockSeconds=1.8,cooldownMs=800,
 launchSpeed=50,dropSeconds=.12,burnSeconds=7,acceleration=130,speed=650,coastDrag=3,turnRate=1.9,
 lifeSeconds=24,activeRange=1800,inertialSeconds=8,leadSeconds=2,proximityRadius=3,
 hitRadius=5,flareAttraction=0,damage=95,radar={part='VSCF16Radar',minimum=10},
 types={['Base.VSCF16StoreAIM120B']={projectile='Base.VSCF16AIM120B'}},stations={}}
-- Mounted mesh bounds minus the released mesh bounds, preserving the real
-- AMRAAM position rather than reusing the shorter Sidewinder's centre.
local centres={
 ['1']={x=4.885,y=.05114588,z=-.99633729},['9']={x=-4.885,y=.05114593,z=-.99633729},
 ['2']={x=3.7,y=-.29083751,z=-.83145377},['8']={x=-3.7,y=-.29083751,z=-.83145377},
 ['3']={x=2.8762,y=-.26679658,z=-.67179561},['7']={x=-2.8762,y=-.26679658,z=-.67179561}}
for _,station in ipairs(F16.MissileDefinition.stations)do
 local spec={};for key,value in pairs(station)do spec[key]=value end
 spec.point=centres[station.part:match('Store(%d+)_')];radar.stations[#radar.stations+1]=spec
end
-- Game-scaled, continuous illumination. There is no autonomous seeker phase.
-- Only two stations accept the Sparrow in the existing F-16 loadout.
local sparrow={guidance='semiActiveRadar',range=6000,acquireCone=.38,lockSeconds=1.5,cooldownMs=950,
 launchSpeed=44,dropSeconds=.12,burnSeconds=7,acceleration=110,speed=570,coastDrag=3,turnRate=1.7,
 lifeSeconds=20,proximityRadius=2,damage=90,radar=radar.radar,
 types={['Base.VSCF16StoreAIM7F']={projectile='Base.VSCF16AIM7F'}},
 stations={
  {part='VSCF16Store3_1',pylon='VSCF16Pylon3',side='left',point={x=2.876949,y=-.34568609,z=-.09140346}},
  {part='VSCF16Store7_1',pylon='VSCF16Pylon7',side='right',point={x=-2.877051,y=-.34568609,z=-.09140346}},
 }}
F16.MissileDefinition.modes={fox1=sparrow,fox3=radar}
for _,kind in ipairs({'AIM9L','AIM9M','AIM9X','AIM7F','AIM120B'})do VSC.MissileBodies.register('Base.VSCF16'..kind)end
return F16.MissileDefinition

-- Aircraft presentation over stock mechanics actions. No parallel condition state or Java.
require "VSC/AircraftMechanics"
require "F16/LoadoutDefinition"
F16=F16 or {}
F16.LandingGearMechanics={
    names={VSCF16Tailhook="Tailhook",VSCF16Gun="Gun",VSCF16GunAmmo="GunAmmo",VSCF16FlaresLeft="FlaresLeft",VSCF16FlaresRight="FlaresRight",TireFrontLeft="NoseWheel",TireRearLeft="LeftWheel",TireRearRight="RightWheel",
        SuspensionFrontLeft="NoseStrut",SuspensionRearLeft="LeftStrut",SuspensionRearRight="RightStrut",
        BrakeRearLeft="LeftBrake",BrakeRearRight="RightBrake",Engine="Engine",EngineDoor="EngineCasing",GasTank="Tank",VSCF16TankCasing="TankCasing",VSCF16Radome="Radome",VSCF16Radar="Radar",Battery="Battery",
        SeatFrontLeft="Seat",Radio="Radio",HeadlightLeft="LandingLight",VSCF16Canopy="Canopy"},
    systems={
        {key="Powerplant",ids={"Engine","EngineDoor"}}, {key="Weapons",ids={"VSCF16Gun","VSCF16GunAmmo"}}, {key="Fuel",ids={"GasTank","VSCF16TankCasing"}},
        {key="Cockpit",ids={"VSCF16Canopy","SeatFrontLeft","VSCF16Radome","VSCF16Radar"}},
        {key="Gear",ids={"TireFrontLeft","SuspensionFrontLeft","TireRearLeft","SuspensionRearLeft",
            "BrakeRearLeft","TireRearRight","SuspensionRearRight","BrakeRearRight","VSCF16Tailhook"}},
        {key="Electrical",ids={"Battery","Radio","HeadlightLeft","VSCF16FlaresLeft","VSCF16FlaresRight"}}, {key="Underwing",ids=F16.LoadoutDefinition.managedParts}, {key="Other",ids={}},
    },
    -- Hide obsolete car template carriers, not unknown parts added by extensions.
    hidden={TireFrontRight=true,SuspensionFrontRight=true,Muffler=true,Heater=true,
        Windshield=true,HeadlightRight=true},
    zones={
        {id="VSCF16Canopy",x=140,y=88}, {id="SeatFrontLeft",x=140,y=116},
        {id="TireFrontLeft",x=140,y=150}, {id="SuspensionFrontLeft",x=170,y=150},
        {id="GasTank",x=140,y=202}, {id="Engine",x=140,y=290}, {id="EngineDoor",x=180,y=290},
        {id="TireRearLeft",x=99,y=252}, {id="SuspensionRearLeft",x=69,y=252},
        {id="BrakeRearLeft",x=39,y=252}, {id="TireRearRight",x=181,y=252},
        {id="SuspensionRearRight",x=211,y=252}, {id="BrakeRearRight",x=241,y=252},
        {id="Battery",x=40,y=420}, {id="Radio",x=140,y=420}, {id="HeadlightLeft",x=240,y=420},
    },
}
local data=F16.LandingGearMechanics
data.script='Base.VSCF16Block40';data.labelPrefix='IGUI_VSCF16Mechanics';data.partPrefix='IGUI_VehiclePartVSCF16';data.nameKey='IGUI_VehicleNameVSCF16Block40'
data.texturePrefix='media/ui/vehicles/mechanic overlay/vsc_f16_';data.overlays={VSCF16Canopy='Canopy',SeatFrontLeft='Seat',Engine='Engine'}
data.excludeCondition={Underwing=true};data.engineLabel=function(v)return F16.EngineTelemetry and F16.EngineTelemetry.powerLabel(v)end
-- Numbered mounting stations, including the centreline and conformal mount.
-- Keep membership derived from the loadout data, not duplicated part-name lists.
local positions={{18,266},{48,254},{78,242},{108,230},{140,302},{172,230},
    {202,242},{232,254},{262,266},{108,192},{172,192},{140,155}}
local nodes={};local exposed={}
for _,id in ipairs(F16.LoadoutDefinition.managedParts)do exposed[id]=true end
for _,station in ipairs(F16.LoadoutDefinition.stations)do
    local number=tonumber(station.number);local position=assert(positions[number])
    local ids={};local seen={}
    local function add(id)if id and exposed[id] and not seen[id]then ids[#ids+1]=id;seen[id]=true end end
    add(station.pylon);add(station.rack)
    for _,id in ipairs(station.stores)do add(id)end
    nodes[#nodes+1]={label=tostring(station.number),x=position[1],y=position[2],ids=ids}
end
data.diagrams={Underwing={zones=nodes,overlays={},titleKey='IGUI_VSCF16MechanicsUnderwing'}}
local function node(label,x,y,ids)return {label=label,x=x,y=y,ids=ids}end
data.diagrams.Powerplant={zones={node('1',140,290,{'Engine'}),node('2',180,290,{'EngineDoor'})},overlays={Engine='Engine'}}
data.diagrams.Weapons={zones={node('1',100,145,{'VSCF16Gun'}),node('2',180,195,{'VSCF16GunAmmo'})},overlays={}}
data.diagrams.Fuel={zones={node('1',140,202,{'GasTank'}),node('2',180,202,{'VSCF16TankCasing'})},overlays={}}
data.diagrams.Cockpit={zones={node('1',140,88,{'VSCF16Canopy'}),node('2',140,120,{'SeatFrontLeft'}),
 node('3',140,48,{'VSCF16Radome'}),node('4',180,64,{'VSCF16Radar'})},overlays={VSCF16Canopy='Canopy',SeatFrontLeft='Seat'}}
data.diagrams.Gear={zones={node('1',140,150,{'TireFrontLeft','SuspensionFrontLeft'}),
 node('2',90,272,{'TireRearLeft','SuspensionRearLeft','BrakeRearLeft'}),
 node('3',190,272,{'TireRearRight','SuspensionRearRight','BrakeRearRight'}),node('4',140,365,{'VSCF16Tailhook'})},overlays={}}
data.diagrams.Electrical={zones={node('1',100,205,{'Battery'}),node('2',180,145,{'Radio'}),node('3',140,170,{'HeadlightLeft'}),
 node('4',65,300,{'VSCF16FlaresLeft'}),node('5',215,300,{'VSCF16FlaresRight'})},overlays={}}
data.diagrams.Other={zones={},auto=true,overlays={}}
for key,diagram in pairs(data.diagrams)do
 diagram.titleKey=data.labelPrefix..key
 diagram.nodeLabelKey=key=='Underwing' and 'UI_VSC_MechanicsStation' or 'UI_VSC_MechanicsNode'
end
F16.LandingGearMechanics=VSC.AircraftMechanics.new(data)
return F16.LandingGearMechanics

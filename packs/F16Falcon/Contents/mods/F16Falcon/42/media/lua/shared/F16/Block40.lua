require "F16/Definition"
require "F16/Gun"
require "F16/MissileDefinition"
require "F16/BombDefinition"
require "F16/MaterialDefinition"
require "F16/CockpitDebugDefinition"
require "F16/LoadoutDefinition"
require "F16/NavigationLights"
require "F16/FormationLights"
require "F16/SmokeDefinition"
require "F16/MotionDefinition"
require "F16/GearThrottleMotion"
require "F16/HUDDefinition"
require "F16/CockpitAvionicsDefinition"
require "F16/EffectMotion"
require "F16/WaterMaterials"
require "F16/WalkSurfaces"
require "F16/WingCollision"
require "F16/VisualLifecycle"
require "VSC/FlightTuning"
-- External Block 40 integration prototype. Forces/inertia are provisional tuning,
-- not validated specifications or a historically audited FlightGear avionics port.
local rig=VSC.Registry.vehicles["Base.VSCF16Rig"]
local function copy(value)
    if type(value)~="table" then return value end
    local result={};for k,v in pairs(value) do result[k]=copy(v) end;return result
end
local aircraft=copy(rig)
aircraft.id="F16FalconBlock40"
aircraft.sandboxGroup="F16Falcon"
aircraft.modelInvertX=true
aircraft.script="Base.VSCF16Block40"
aircraft.engineShield={part="EngineDoor",maxLoss=.6}
aircraft.fuelShield={part="VSCF16TankCasing",maxLoss=0}
aircraft.fuel={externalParts=F16.LoadoutDefinition.externalParts,tanks=F16.LoadoutDefinition.tanks,densityKgL=.8}
aircraft.variant={family="F16C",block=40,year=1993,integration="static-external",calibrated=false}
-- USAF F-16-family nominal baseline; exact Block 40 airframe audit remains pending.
-- Internal native fill remains calibrated; external fuel and installed dry stores are additive.
aircraft.mass={emptyKg=8936,fullInternalFuelKg=3175,defaultFuelPreset="full",
    ratedTakeoffKg=17010,statePart="Engine",nativeFuelPart="GasTank",managedParts=F16.LoadoutDefinition.managedParts}
aircraft.gear={nativeWheelForceLimit=6000,stiffness=90,compressionDamping=6.5,reboundDamping=5.6,
    maxCompression=0.7,minimumUp=0.35,loadFactor=3,
    wheels={{id="FrontLeft",point={x=0.031205,y=-1.91735,z=3.02153},loadShare=0.16},
        {id="RearLeft",point={x=1.219365,y=-1.805055,z=-0.56097},loadShare=0.42},
        {id="RearRight",point={x=-1.231015,y=-1.80508,z=-0.560945},loadShare=0.42}}}
-- Cosmetic emitters use the existing wheel contact points, not duplicated mounts.
aircraft.wheelEffects={touchdownSpeed=12}
-- Fixed rated thrust: adding mass must not create additional engine power.
aircraft.flight.maxThrustN=76300
-- Provisional installed-engine tuning, not a measured F110 performance map.
aircraft.flight.afterburner={maxThrustN=120100,fuelMultiplier=4,controlRate=1,detentSeconds=.35}
aircraft.physics.coupleArm=3
aircraft.flight.area=28 -- provisional, approximately 300 square feet
-- Mass-era takeoff tuning, not a measured F-16 polar; fixed thrust and real weight remain.
aircraft.flight.liftOffset=0.5
-- Prototype clean-airframe glide polar, not a measured Block 40 flight envelope.
-- Best L/D about 13.9 versus the inherited car-rig polar's 10.2; brakes/stall remain active.
aircraft.flight.drag=0.022
aircraft.flight.inducedDrag=0.059
aircraft.flight.postStallDrag=1.1 -- provisional separated-flow drag, not a measured Block 40 polar
-- Provisional automatic trailing-edge schedule, not an audited F-16 FLCS law.
-- Angles are physical trailing-edge-down radians on BOTH sides; Core handles mixing.
-- Mathematical schedule adapted from the pinned FlightGear LEF reference; aero increments provisional.
aircraft.flight.lef={maxRad=math.rad(25),rateRadS=math.rad(25),groundRad=0,gearRad=math.rad(15),
    alphaFilterRate=7.25,alphaLeadGain=2,alphaGain=1.38,pressureGain=math.rad(9.05),offsetRad=math.rad(1.45),
    referencePressurePa=101325,servoSeconds=.136,minimumSpeed=3,mainWheelCount=2,
    stallGainRad=math.rad(5),slopeGain=.08,maxLiftGain=.22,dragGain=.015,
    pitchCoefficient=.005,meanChordM=3.45,maxPitchAcceleration=.12,
    flowFadeStart=math.rad(65),flowFadeEnd=math.rad(90),slipFadeStart=math.rad(40),slipFadeEnd=math.rad(80)}
aircraft.flight.flaperons={maxDownRad=math.rad(25),maxUpRad=math.rad(20),rollRad=math.rad(18),rateRadS=math.rad(30),
    takeoffRad=math.rad(10),landingRad=math.rad(20),turnRad=math.rad(8),aoaRad=math.rad(10),
    takeoffThrottle=.15,goAroundThrottle=.8,goAroundDelta=.15,minimumSpeed=3,
    speedFadeStart=1.3,speedFadeEnd=2,takeoffEndRatio=1.4,
    stallFadeStart=.85,stallFadeEnd=1.3,aoaStartRatio=.3,aoaFullRatio=.8,
    liftGain=.7,maxLiftGain=.6,dragGain=.35,
    -- Provisional outboard share, not a measured aerodynamic distribution.
    ailerons={maxDownRad=math.rad(21.5),maxUpRad=math.rad(21.5),rollRad=math.rad(21.5),rateRadS=math.rad(80),areaShare=.22,commonRatio=1}}

-- Pack-owned full-fuel rotation reference; shared sandbox calibration keeps weight real.
aircraft.flight.takeoffCalibration={defaultKmh=99,luaMaxKmh=99,rotationAoA=0.2,
    referenceMassKg=aircraft.mass.emptyKg+aircraft.mass.fullInternalFuelKg}
aircraft.ground.requiredParts={"TireFrontLeft","SuspensionFrontLeft","TireRearLeft","SuspensionRearLeft","TireRearRight","SuspensionRearRight"}
aircraft.ground.recoverySpeed=0.15
aircraft.ground.recoveryFloorRange=3
-- Rough body-size-based inertia; deliberately not measured aircraft inertias.
aircraft.controls.inertiaPerKg={x=18,y=22,z=5}
VSC.FlightTuning.apply(aircraft)
-- Wheel-anchor Y minus tire radius, matching the native script rather than a flat datum.
aircraft.ground.probes={{x=0.031205,y=-1.91735,z=3.02153},
    {x=1.219365,y=-1.805055,z=-0.56097},{x=-1.231015,y=-1.80508,z=-0.560945}}
aircraft.ground.recoveryHeight=1.78 -- settled chassis datum, separate from individual tire bottoms
aircraft.ground.wheelbase=3.5825
-- Two-centimetre numerical tolerance, not the former 30 cm proximity taxi trigger.
aircraft.ground.touchTolerance=0.02
aircraft.ground.wheelForces=true
aircraft.ground.steeringProbe=1 -- nosewheel; the two main wheels cannot steer the aircraft
aircraft.ground.rest={speed=0.12,vertical=0.2,rate=0.08,delay=0.5,springGain=20,damping=8,maxAcceleration=2}
-- Restore the head position ahead of the seated root; Viewpoint supplies FOV/height.
aircraft.cockpit.eye={x=0,y=0.85,z=4.05}
-- Explicit local mount: independent of per-instance collision-script extents.
aircraft.landingLights={HeadlightLeft={x=.16,y=-1.45,z=3.3}}
aircraft.exhaustLight={point=VSC.Math.v(0,.01,-3.65)}
aircraft.weapons.cannon.position={x=0.45,y=0.2,z=5.0}
aircraft.weapons.cannon.part="VSCF16Gun"
aircraft.weapons.cannon.item="Base.VSCF16M61A1"
aircraft.weapons.cannon.ammoPart="VSCF16GunAmmo"
aircraft.weapons.cannon.belt="Base.VSC20Belt"
aircraft.weapons.cannon.roundsPerSecond=100 -- M61A1 high rate: 6000 rounds/minute.
aircraft.weapons.cannon.lifeSeconds=3
aircraft.weapons.cannon.sound="M16Shoot"
aircraft.weapons.missiles=F16.MissileDefinition
aircraft.weapons.missiles.radar={part='VSCF16Radar',minimum=10}
aircraft.partArmour={VSCF16Radar={part='VSCF16Radome'}}
aircraft.weapons.bombs=F16.BombDefinition
aircraft.damage={missileParts={VSCF16Radar=.6,Engine=1,GasTank=.6,Battery=.7,Radio=.6,VSCF16Canopy=.7,
 TireFrontLeft=.8,TireRearLeft=.8,TireRearRight=.8,SuspensionFrontLeft=.6,SuspensionRearLeft=.6,SuspensionRearRight=.6}}
-- Private Lua contact scripts: one leased copy per loaded aircraft, on each client/server VM.
aircraft.contacts={poolPrefix="Base.VSCF16Contact_",poolSize=128,worldLevels=32,protrusion=24,
    minorHeight=1,enterMargin=1.25,exitMargin=.65,lookAheadSeconds=.3,maxLookAhead=32,
    intervalMs=200,maxSquares=2048}
aircraft.restoreVisuals=F16.VisualLifecycle.restore
aircraft.motion=copy(F16.MotionDefinition)
local toeBrakeChannels={VSCCockpitPedalL="toeBrakeLeft",VSCCockpitPedalR="toeBrakeRight"}
for _,part in ipairs(aircraft.motion) do
    local channel=toeBrakeChannels[part.part]
    if channel then
        for _,step in ipairs(part.cockpit.steps) do
            if step.input=="brake" then step.additionalInput=channel end
        end
    end
end
for _,patch in ipairs(F16.GearThrottleMotion.patches) do
    for _,g in ipairs(aircraft.motion) do
        if g.part==patch.part or patch.compression and g.part:sub(1,#patch.part+7)==patch.part.."Texture" then
            if patch.compression then g.compression=copy(patch.compression) end
            if patch.model then g.model=patch.model end
        end
    end
end
for _,g in ipairs(F16.GearThrottleMotion.children) do aircraft.motion[#aircraft.motion+1]=copy(g) end
for _,g in ipairs(F16.EffectMotion) do aircraft.motion[#aircraft.motion+1]=copy(g) end
for _,g in ipairs(F16.WaterMaterials) do aircraft.motion[#aircraft.motion+1]=copy(g) end
aircraft.effects={idleExhaust=.12,humidityStart=.5,humidityFull=.85,alphaStart=math.rad(6),alphaFull=math.rad(16),loadStart=1.3,loadFull=3,maximumSlip=math.rad(40),speedStart=10,speedFull=25,fadeRate=1.6,pulseRate=9}
aircraft.effects.textures={}
for i=0,5 do aircraft.effects.textures[#aircraft.effects.textures+1]="VSC_F16JetFrame"..i..".png" end
aircraft.instrumentTextures=F16.MaterialDefinition.instruments
aircraft.debugVisualLayers=F16.CockpitDebugDefinition
aircraft.transparentTextures={}
for _,texture in ipairs(F16.MaterialDefinition.transparent)do aircraft.transparentTextures[#aircraft.transparentTextures+1]=texture end
for _,texture in ipairs(F16.WaterMaterialTextures) do
    if texture:find("CanopyWear") then aircraft.transparentTextures[#aircraft.transparentTextures+1]=texture
    else aircraft.effects.textures[#aircraft.effects.textures+1]=texture end
end
-- Area schedule only: afterburner opens the nozzle, without thrust vectoring.
aircraft.engineRotation={fullRpm=6000,idleRpm=900,degreesPerSecond=10000,spinUp=.35,spinDown=.16}
aircraft.nozzle={off=1,idle=.8,full=.1,afterburner=1}
-- Source inner rail penetrates the body by 4.913 mm at closure; retain 2 mm clearance.
aircraft.canopy={doorPart="VSCF16Canopy",closedLift=.007}
aircraft.walkSurfaces=F16.WalkSurfaces
aircraft.water={contactRange=8,floodDepth=.12,
    enginePoints={VSC.Math.v(0,-.65,-2.4),VSC.Math.v(0,-1.05,3.2)},contactPoints={
    -- Native central hull corners (1.5 x 2.8 x 8m), including nose-down contact.
    VSC.Math.v(-.75,-1.4,4),VSC.Math.v(.75,-1.4,4),VSC.Math.v(-.75,1.4,4),VSC.Math.v(.75,1.4,4),
    VSC.Math.v(-.75,-1.4,-4),VSC.Math.v(.75,-1.4,-4),VSC.Math.v(-.75,1.4,-4),VSC.Math.v(.75,1.4,-4)},floatHeight=aircraft.physics.heightScale-.4,deckFloor=1,
    exit={x=1.05,z=3.6},deck={{xmin=-.9,xmax=.9,zmin=-3.5,zmax=5},
    {xmin=-3.2,xmax=3.2,zmin=-1,zmax=1.2},{xmin=.5,xmax=1.6,zmin=2.8,zmax=4.4}}}
aircraft.navigationLights=F16.NavigationLights
aircraft.formationLights=F16.FormationLights
aircraft.smokePods=F16.SmokeDefinition
aircraft.walkCollision=F16.WingCollision
aircraft.retraction={statePart="SeatFrontLeft",seconds=5,minimumClearance=2}
aircraft.gear.landing={softSink=2.5,referenceMassKg=12111,damageGain=2,damageScale=.7,rearmClearance=.15,rearmSeconds=.15,captureHeight=2}
aircraft.ground.surfaces={hard={grip=1,brake=1},gravel={grip=.65,brake=.65},grass={grip=.5,brake=.45},dirt={grip=.55,brake=.5},sand={grip=.3,brake=.3},unknown={grip=.65,brake=.65}}
aircraft.flight.stallWarning={enterRatio=.8,exitRatio=.65,delaySeconds=.15,minimumSpeed=3,sound="VSCF16StallWarning",repeatMs=1600}
aircraft.gear.nativeWheelForceLimit=0 -- All physical support now uses the three Lua gear probes.
require 'VSC/AircraftVersioning'
aircraft.scriptVersion={current=191,minimumSupported=160,statePart='SeatFrontLeft',recoveryPart='VSCF16Recovery'}
VSC.Registry.register(aircraft)
require "F16/StorageProfiles"

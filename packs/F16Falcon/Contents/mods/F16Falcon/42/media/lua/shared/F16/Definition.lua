require "VSC/Registry"
VSC.Mods.register("F16Falcon",{name="General Dynamics F-16CM Block 40 Fighting Falcon"})
require "VSC/Weapons/Geometry"
-- Physics laboratory coefficients for a VANILLA SPORTS-CAR RIG, not real F-16 specifications.
VSC.Registry.register({
    id="F16Falcon",script="Base.VSCF16Rig",prototype=true,
    physics={origin="chassis-center",gravity=10,stepSeconds=0.01,impulseGain=30,heightScale=2.44949,
        coupleArm=1,maxFrameSeconds=0.1,maxForcePerKg=120},
    flight={area=12,density=1.225,liftOffset=0.15,liftSlope=4.5,stallAngle=0.35,
        maxLift=1.6,airbrakeDrag=0.10,drag=0.03,inducedDrag=0.08,thrustWeight=1.4,sideDrag=0.6},
    controls={pitchRate=0.85,rollRate=1.8,yawRate=0.45,rateGain=4,maxAcceleration=3,
        referenceSpeed=35,directGain=2,passiveDamping=0.8,inertiaPerKg={x=1.25,y=1.35,z=0.24}},
    ground={probes={{x=0,y=-0.25,z=0.7},{x=-0.4,y=-0.25,z=-0.7},{x=0.4,y=-0.25,z=-0.7}},
        contactTolerance=0.30,fullContactTolerance=0.08,wheelbase=1.4,steeringAngle=0.55,fadeSpeed=12,maxYawRate=0.65,
        yawGain=8,maxYawAcceleration=2,stickStartSpeed=12,stickBlendSpeed=18,
        lateralGain=4,gripAcceleration=6,brakeGain=3,brakeAcceleration=6,reverseSpeed=2,reverseGain=2,reverseAcceleration=3},
    cockpit={eye={x=0,y=0.5,z=0.1}},
    weapons={cannon={position={x=0,y=0,z=1.8},direction={x=0,y=0,z=1},muzzleVelocity=1000}},
    hardpoints={},loadouts={},
})

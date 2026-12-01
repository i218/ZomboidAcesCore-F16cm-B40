require "VSC/FuelSystem"
require "VSC/AircraftSystems"
F16=F16 or {};F16.Fuel=VSC.FuelSystem.new{script='Base.VSCF16Block40',part='GasTank',item='Base.VSCF16InternalTank',initKey='f16TankInitialized',
 rpmReference=2500,rateDivisor=300,reserveFraction=.1,leakThreshold=70,leakDivisor=70000,
 drawGroups={{'VSCF16Store5_1'},{'VSCF16Store4_1','VSCF16Store6_1'},{'VSCF16Store12_1'}}}
VSC.AircraftSystems.bind('Base.VSCF16Block40','fuel',F16.Fuel)
return F16.Fuel

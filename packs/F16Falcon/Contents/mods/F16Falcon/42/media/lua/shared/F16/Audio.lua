require "VSC/AircraftSystems"
F16=F16 or {}
F16.Audio=VSC.AircraftSystems.bind('Base.VSCF16Block40','audio',{
 range=350,idleExt='VSCF16IdleExt',militaryExt='VSCF16MilitaryExt',afterburnerExt='VSCF16AfterburnerExt',
 idleInt='VSCF16IdleInt',militaryInt='VSCF16MilitaryInt',afterburnerInt='VSCF16AfterburnerInt',whine='VSCF16Whine',
 airflow='VSCF16Airflow',buffet='VSCF16Buffet',start='VSCF16Start',shutdown='VSCF16Shutdown',
 gearTransit='VSCF16GearTransit',gearOpen='VSCF16GearOpen',gearLock='VSCF16GearLock',touchdown='VSCF16Touchdown',
 canopy='VSCF16Canopy',canopyLock='VSCF16CanopyLock',canopyVolume=.2})
return F16.Audio

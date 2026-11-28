require "F16/Instruments"
require "VSC/CockpitLighting"
VSC.AircraftSystems.bind('Base.VSCF16Block40','lighting',{mode=F16.Instruments.mode,parts={{id='VSCInstrumentDay',mode=1},{id='VSCInstrumentNight',mode=2},
 {id='VSCDisplayOff',mode=0},{id='VSCDisplayDay',mode=1},{id='VSCDisplayNight',mode=2}}})
F16.InstrumentLights={update=VSC.CockpitLighting.update}

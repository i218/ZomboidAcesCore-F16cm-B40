require "VSC/EngineTelemetry"
F16=F16 or {};F16.EngineTelemetry=VSC.EngineTelemetry
VSC.AircraftSystems.bind('Base.VSCF16Block40','engineLabel',{key='IGUI_VSCF16EngineThrust'})
return F16.EngineTelemetry

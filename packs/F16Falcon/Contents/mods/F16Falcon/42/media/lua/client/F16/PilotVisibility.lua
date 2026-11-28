require "VSC/PilotVisibility"
F16=F16 or {};F16.PilotVisibility=VSC.PilotVisibility
VSC.AircraftSystems.bind('Base.VSCF16Block40','pilotVisibility',{seat=0})
return F16.PilotVisibility

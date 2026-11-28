require "VSC/IsometricOverlay"
require "F16/IsometricModels"
require "F16/IsometricContours"
VSC.AircraftSystems.bind("Base.VSCF16Block40","isometric",{models=F16.IsometricModels,contours=F16.IsometricContours,radius=11})

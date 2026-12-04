require "F16/MotionParts"
require "VSC/VisualLifecycle"
F16.VisualLifecycle=VSC.VisualLifecycle.new{motionInit='F16.MotionParts.init',motion=F16.MotionParts,
 restore={function(v)if F16.EscapeVisual then F16.EscapeVisual.init(v)end end,function(v)if F16.Stores then F16.Stores.init(v)end end},
 lights={{id='VSCInstrumentDay',mode=1},{id='VSCInstrumentNight',mode=2},
 {id='VSCDisplayOff',mode=0},{id='VSCDisplayDay',mode=1},{id='VSCDisplayNight',mode=2}}}
return F16.VisualLifecycle

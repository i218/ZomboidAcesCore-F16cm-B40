require "VSC/GearParts"
F16=F16 or {};F16.LandingGearState=VSC.GearParts.new{
 {id='FrontLeft',wheel='Base.VSCF16NoseWheel',strut='Base.VSCF16NoseStrut'},
 {id='RearLeft',wheel='Base.VSCF16MainWheel',strut='Base.VSCF16MainStrut'},
 {id='RearRight',wheel='Base.VSCF16MainWheel',strut='Base.VSCF16MainStrut'}}
return F16.LandingGearState

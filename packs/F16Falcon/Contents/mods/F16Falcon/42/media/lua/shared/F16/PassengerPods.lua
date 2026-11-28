require "F16/LoadoutDefinition"
require "VSC/PassengerPods"
require "VSC/AircraftSystems"
F16=F16 or {}
F16.PassengerPods=VSC.PassengerPods.new{script='Base.VSCF16Block40',massKey='f16_passenger_pods',
    items={['Base.VSCF16PassengerPod']=true,['Base.VSCF16PassengerPodChute']=true},seatItem='Base.VSCF16PodSeatProxy',doorItem='Base.VSCF16PodDoorProxy',
    slots={{station=4,seat=1,store='VSCF16Store4_1',pylon='VSCTankPylonL',seatPart='SeatRearLeft',door='VSCF16PodDoorLeft'},
           {station=6,seat=2,store='VSCF16Store6_1',pylon='VSCTankPylonR',seatPart='SeatRearRight',door='VSCF16PodDoorRight'}},
    onInit=function(v)if F16.Stores then F16.Stores.vehicles[v]=true end end}
VSC.AircraftSystems.bind('Base.VSCF16Block40','pods',F16.PassengerPods)
return F16.PassengerPods

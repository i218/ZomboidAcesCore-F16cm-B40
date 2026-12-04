require "F16/CargoDefinition"
require "F16/HandmadeTanks"
require "VSC/CargoStores"
F16.Cargo=VSC.CargoStores.new{script='Base.VSCF16Block40',items=F16.CargoDefinition.items,
    bindings=F16.CargoDefinition.bindings,qualityKey='f16BuildQuality',crafting=F16.HandmadeTanks}
return F16.Cargo

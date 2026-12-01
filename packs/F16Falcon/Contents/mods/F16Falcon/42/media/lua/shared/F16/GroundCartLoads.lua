require "VSC/GroundCart"
F16 = F16 or {}
F16.GroundCartLoads = {
 ["Base.VSCF16StoreAIM9L"] = "AIM9L",
 ["Base.VSCF16StoreAIM9M"] = "AIM9M",
 ["Base.VSCF16StoreAIM9X"] = "AIM9X",
 ["Base.VSCF16StoreCATM9L"] = "CATM9L",
 ["Base.VSCF16StoreAIM7F"] = "AIM7F",
 ["Base.VSCF16StoreAIM120B"] = "AIM120B",
 ["Base.VSCF16StoreAGM65B"] = "AGM65B",
 ["Base.VSCF16StoreAGM65D"] = "AGM65D",
 ["Base.VSCF16StoreAGM84"] = "AGM84",
 ["Base.VSCF16StoreAGM88"] = "AGM88",
 ["Base.VSCF16StoreAGM119"] = "AGM119",
 ["Base.VSCF16StoreAGM154A"] = "AGM154A",
 ["Base.VSCF16StoreAGM158"] = "AGM158",
 ["Base.VSCF16StoreMK82"] = "MK82",
 ["Base.VSCF16StoreMK82AIR"] = "MK82AIR",
 ["Base.VSCF16StoreMK83"] = "MK83",
 ["Base.VSCF16StoreMK84"] = "MK84",
 ["Base.VSCF16StoreGBU12"] = "GBU12",
 ["Base.VSCF16StoreGBU24"] = "GBU24",
 ["Base.VSCF16StoreGBU31"] = "GBU31",
 ["Base.VSCF16StoreGBU54"] = "GBU54",
 ["Base.VSCF16StoreCBU87"] = "CBU87",
 ["Base.VSCF16StoreCBU105"] = "CBU105",
 ["Base.VSCF16StoreB617"] = "B617",
 ["Base.VSCF16StoreB6112"] = "B6112",
 ["Base.VSCF16StoreLAU68"] = "LAU68",
}
for kind,model in pairs(F16.GroundCartLoads) do VSC.GroundCart.register(kind,model) end
return F16.GroundCartLoads

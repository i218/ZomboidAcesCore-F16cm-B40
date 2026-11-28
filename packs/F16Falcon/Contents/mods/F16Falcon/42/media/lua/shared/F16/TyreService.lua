require "VSC/TyreService"
F16=F16 or {}
-- CraftRecipe rejects common enabled/debugOnly keys in its own property loop.
-- Reserve a valid empty recipe, then disable it through the common loader.
local kitRecipe=ScriptManager.instance:getCraftRecipe('Base.VSCF16RepairTyreKit')
if kitRecipe and kitRecipe:getInputCount()==0 then
    kitRecipe:LoadCommonBlock('craftRecipe VSCF16RepairTyreKit { enabled = false, }')
end
F16.TyreService=VSC.TyreService.new{
    wheels={
        ['Base.VSCF16NoseWheel']={tyre='Base.VSCF16NoseTyre',rim='Base.VSCF16NoseRim'},
        ['Base.VSCF16MainWheel']={tyre='Base.VSCF16MainTyre',rim='Base.VSCF16MainRim'},
    },
    kit={recipe='Base.VSCF16RepairTyreKit',
        items={'damnCraft.TireRepairTools','damnCraft.TireRepairRubberSolution','damnCraft.TireRepairStrips'},
        body=[[craftRecipe VSCF16RepairTyreKit {
            timedAction = Making, time = 180, Tags = InHandCraft,
            category = Mechanical, SkillRequired = Mechanics:3, xpAward = Mechanics:4,
            AllowBatchCraft = false, OnCreate = F16.TyreService.repairKit,
            inputs {
                item 1 [Base.VSCF16NoseTyre;Base.VSCF16MainTyre] mode:keep flags[IsDamaged;AllowDestroyedItem],
                item 1 [damnCraft.TireRepairTools] mode:keep,
                item 1 [damnCraft.TireRepairRubberSolution],
                item 1 [damnCraft.TireRepairStrips],
            }
            outputs { }
        }]],
    },
}
-- Shared Lua loads after item scripts and before the crafting tag catalogue is built.
F16.TyreService.enableKitRecipe()
Events.OnGameBoot.Add(F16.TyreService.enableKitRecipe)
return F16.TyreService

require 'VSC/ComponentRepairs'
F16=F16 or {}
F16.RadarRepairs=VSC.ComponentRepairs.new{items={['Base.VSCF16Radar']=true},perk=Perks.Electricity,minimum=6,maximum=10,
 methods={components={base=8,step=4},sensor={base=14,step=6}}}
F16.RadomeRepairs=VSC.ComponentRepairs.new{items={['Base.VSCF16Radome']=true},perk=Perks.Mechanics,minimum=3,maximum=7,
 methods={tape={base=8,step=2},kit={base=25,step=5}}}
local manager=ScriptManager.instance
local recipe=manager:getCraftRecipe('Base.VSCF16RepairRadomeKit')
if recipe and recipe:getInputCount()==0 then recipe:LoadCommonBlock('craftRecipe VSCF16RepairRadomeKit { enabled = false, }')end
function F16.RadomeRepairs.enableKit()
 local recipe=manager:getCraftRecipe('Base.VSCF16RepairRadomeKit')
 if not recipe or recipe:isEnabled()then return end
 for _,kind in ipairs({'damnCraft.PlasticWeldingGun','damnCraft.PlasticWeldingStaples100Pack'})do
  local item=manager:getItem(kind);if not item or item:getFullName()~=kind then return end
 end
 local name=recipe:getName()
 recipe:PreReload()
 recipe:Load(name,[[craftRecipe VSCF16RepairRadomeKit {
  timedAction = Making, time = 240, Tags = InHandCraft, category = Mechanical,
  SkillRequired = Mechanics:3, xpAward = Mechanics:8, AllowBatchCraft = false,
  OnCreate = F16.RadomeRepairs.kit,
  inputs {
   item 1 [Base.VSCF16Radome] mode:keep flags[IsDamaged;AllowDestroyedItem],
   item 1 [damnCraft.PlasticWeldingGun] mode:keep,
   item 1 [damnCraft.PlasticWeldingStaples100Pack],
  }
  outputs { }
 }]])
 recipe:OnPostWorldDictionaryInit();recipe:calculateScriptVersion()
end
F16.RadomeRepairs.enableKit()
Events.OnGameBoot.Add(F16.RadomeRepairs.enableKit)
return {radar=F16.RadarRepairs,radome=F16.RadomeRepairs}

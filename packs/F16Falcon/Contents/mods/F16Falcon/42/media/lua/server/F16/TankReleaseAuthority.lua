require "F16/TankRelease"
local last=setmetatable({},{__mode='k'})
Events.OnClientCommand.Add(function(module,command,player,args)
    if module~='F16TankRelease' or command~='release' or type(args)~='table' or not player then return end
    local now=getTimestampMs();if last[player] and now-last[player]<500 then return end;last[player]=now
    F16.TankRelease.release(player:getVehicle(),player,args.scope)
end)

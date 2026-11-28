require "F16/Escape"
Events.OnClientCommand.Add(function(module,command,player,args)
    if module=='F16Escape' and command=='eject' and type(args)=='table' then F16.Escape.eject(player) end
end)

#version 330
// Generated source material data. Shared lighting is owned by Core.
vec2 materialResponse(vec2 uv) {
    uv=fract(uv);
    if(uv.x>=0.000000000 && uv.y>=0.000000000 && uv.x<=0.592285156 && uv.y<=0.910644531)return vec2(0.50000000,50.00000000);
    if(uv.x>=0.000000000 && uv.y>=0.910644531 && uv.x<=0.498535156 && uv.y<=0.969238281)return vec2(0.00000000,10.00000000);
    if(uv.x>=0.498535156 && uv.y>=0.910644531 && uv.x<=0.730468750 && uv.y<=0.962402344)return vec2(0.50000000,50.00000000);
    if(uv.x>=0.592285156 && uv.y>=0.000000000 && uv.x<=0.969726562 && uv.y<=0.896972656)return vec2(0.00000000,12.00000000);
    if(uv.x>=0.730468750 && uv.y>=0.910644531 && uv.x<=0.824218750 && uv.y<=0.958984375)return vec2(0.50000000,40.00000000);
    if(uv.x>=0.824218750 && uv.y>=0.910644531 && uv.x<=0.938476562 && uv.y<=0.953613281)return vec2(0.00000000,2.00000000);
    if(uv.x>=0.938476562 && uv.y>=0.910644531 && uv.x<=0.994628906 && uv.y<=0.953125000)return vec2(0.00000000,2.00000000);
    return vec2(0.0,2.0);
}
#include "vsc_iso_surface_fragment"

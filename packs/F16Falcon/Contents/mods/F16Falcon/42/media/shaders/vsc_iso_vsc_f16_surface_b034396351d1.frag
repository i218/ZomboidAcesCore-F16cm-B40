#version 330
// Generated source material data. Shared lighting is owned by Core.
vec2 materialResponse(vec2 uv) {
    uv=fract(uv);
    if(uv.x>=0.000000000 && uv.y>=0.000000000 && uv.x<=0.503906250 && uv.y<=0.503906250)return vec2(0.28600000,10.00000000);
    if(uv.x>=0.000000000 && uv.y>=0.503906250 && uv.x<=0.250488281 && uv.y<=0.757812500)return vec2(0.00000000,2.00000000);
    if(uv.x>=0.250488281 && uv.y>=0.503906250 && uv.x<=0.501464844 && uv.y<=0.756347656)return vec2(0.20000000,128.00000000);
    if(uv.x>=0.501464844 && uv.y>=0.503906250 && uv.x<=0.752441406 && uv.y<=0.754882812)return vec2(0.00000000,2.00000000);
    if(uv.x>=0.503906250 && uv.y>=0.000000000 && uv.x<=0.987304688 && uv.y<=0.483398438)return vec2(0.40000000,48.00000000);
    if(uv.x>=0.752441406 && uv.y>=0.503906250 && uv.x<=0.988769531 && uv.y<=0.748535156)return vec2(0.20000000,128.00000000);
    return vec2(0.0,2.0);
}
#include "vsc_iso_surface_fragment"

cbuffer SceneFrame : register(b0, space0) {
    column_major float4x4 view_projection;
    column_major float4x4 model;
    float4 camera_position;
};

cbuffer MaterialParams : register(b1, space0) {
    float4 base_color;
    float metallic;
    float roughness;
    float normal_scale;
    float emissive_intensity;
    float4 emissive_color;
};

Texture2D<float4> base_color_texture : register(t0, space0);
Texture2D<float4> normal_texture : register(t1, space0);
Texture2D<float4> orm_texture : register(t2, space0);
Texture2D<float4> emissive_texture : register(t3, space0);
SamplerState material_sampler : register(s0, space0);

struct RainVertex {
    float3 position : POSITION0;
    float3 seed : COLOR0;
    float3 normal : NORMAL0;
    float2 uv : TEXCOORD0;
};

struct RainFragment {
    float4 position : SV_Position;
    float2 uv : TEXCOORD0;
    float opacity : TEXCOORD1;
};

RainFragment crashout_street_rain_vs(RainVertex input) {
    const float2 corner = input.uv - .5;
    const float3 seed_position = input.position - float3(corner * float2(.02, .2), 0);
    const float phase = atan2(model[0][2], model[0][0]) * .159154943;
    const float cycles = input.seed.z < .5 ? 2.0 : 3.0;
    const float height = 12.0 * frac(seed_position.y / 12.0 - cycles * phase);
    const float3 rise = float3(-.11, 1.0, .045);
    const float3 anchor = mul(model, float4(0, 0, 0, 1)).xyz;
    const float3 center = anchor + float3(seed_position.x, 0, seed_position.z) + rise * height;
    const float3 to_eye = camera_position.xyz - center;
    const float distance = length(to_eye);
    const float3 span = cross(rise, to_eye);
    const float3 across = span * rsqrt(max(dot(span, span), .0001));
    const float length_m = lerp(.11, .27, input.seed.x);
    const float width_m = lerp(.009, .022, input.seed.x);
    const float3 world = center + corner.x * width_m * across + corner.y * length_m * rise;
    const float near_fade = smoothstep(1.15, 2.8, distance);
    const float far_fade = 1.0 - smoothstep(24.0, 52.0, distance);
    const float boundary_fade = smoothstep(.08, .40, height) * (1.0 - smoothstep(11.1, 12.0, height));
    // The storefront arcades cover the sidewalks outside this street edge.
    const float shelter = max(smoothstep(3.5, 4.1, height),
                              1.0 - smoothstep(7.15, 7.65, abs(center.x - anchor.x)));
    RainFragment output;
    output.position = mul(view_projection, float4(world, 1));
    output.uv = input.uv;
    output.opacity = near_fade * far_fade * boundary_fade * shelter *
                     lerp(.45, 1.0, input.seed.y);
    return output;
}

float4 crashout_street_rain_fs(RainFragment input) : SV_Target0 {
    const float4 tint = base_color_texture.Sample(material_sampler, input.uv) * base_color;
    const float3 profile = normal_texture.Sample(material_sampler, input.uv).xyz * 2.0 - 1.0;
    const float4 orm = orm_texture.Sample(material_sampler, input.uv);
    const float3 emission = emissive_texture.Sample(material_sampler, input.uv).rgb *
                            emissive_color.rgb * emissive_intensity;
    const float core = 1.0 - abs(input.uv.x * 2.0 - 1.0);
    const float taper = smoothstep(.0, .14, input.uv.y) * (1.0 - smoothstep(.58, 1.0, input.uv.y));
    const float diffuse = lerp(.86, 1.05, saturate(profile.z)) * lerp(.85, 1.0, orm.r);
    return float4(tint.rgb * diffuse + emission, tint.a * input.opacity * core * taper);
}

float3 compact_camera_in_model() {
    const float3 delta = camera_position.xyz - float3(model[0][3], model[1][3], model[2][3]);
    const float3 x = float3(model[0][0], model[1][0], model[2][0]);
    const float3 y = float3(model[0][1], model[1][1], model[2][1]);
    const float3 z = float3(model[0][2], model[1][2], model[2][2]);
    return float3(dot(delta,x)/dot(x,x), dot(delta,y)/dot(y,y), dot(delta,z)/dot(z,z));
}

float4 compact_cabin_surface(VertexOut input, float4 orm, float4 base, bool leather) {
    const float3 normal = normalize(input.world_normal);
    const float3 model_normal = normalize(mul(normal, (float3x3)model));
    const float3 weights = pow(abs(model_normal), 4.0);
    const float3 blend = weights / (weights.x + weights.y + weights.z);
    const float3 grain_uv = input.model_position / (leather ? .074 : .115);
    const float3 grain = normal_texture.Sample(material_sampler, grain_uv.yz).rgb * blend.x +
                         normal_texture.Sample(material_sampler, grain_uv.xz).rgb * blend.y +
                         normal_texture.Sample(material_sampler, grain_uv.xy).rgb * blend.z;

    const float height = grain.r * (leather ? .00023 : .00031);
    const float3 slope_x = cross(ddy(input.world_position), normal);
    const float3 slope_y = cross(normal, ddx(input.world_position));
    const float area = dot(ddx(input.world_position), slope_x);
    const float3 gradient = (slope_x * ddx(height) + slope_y * ddy(height)) *
                            sign(area) / max(abs(area), 1e-12);
    base.rgb *= leather ? grain.b : lerp(.70, 1.02, grain.b);
    orm.g = leather ? grain.g : saturate(grain.g + .07);
    return vice_shade_surface(input, base, orm, normalize(normal - gradient));
}

float compact_tire_groove(float cycle, float half_width, float footprint) {
    const float center = abs(frac(cycle + .5) - .5);
    const float detail = 1.0 - smoothstep(half_width - footprint, half_width + footprint, center);
    return lerp(detail, 2.0 * half_width, saturate((footprint - .16) * 3.0));
}

float4 compact_tire_surface(VertexOut input, float4 orm, float4 base) {
    const float3 p = input.model_position;
    const float2 radial = float2(p.y + .429, (abs(p.z) - 1.196) / .92);
    const float radius = length(radial);
    const float axle = abs(p.x) - .724;
    const float angle = atan2(radial.y, radial.x) / 6.2831853;
    const float tread = smoothstep(.269, .307, radius) * (1.0 - smoothstep(.072, .088, abs(axle)));
    const float tread_band = 1.0 - smoothstep(.051, .074, abs(axle));
    const float chevron = angle * 45.0 + abs(axle) * 16.0;
    const float circumferential = axle * 46.0;
    const float chevron_pixel = max(.012, length(ddx(normalize(radial))) * 7.16 +
        length(ddy(normalize(radial))) * 7.16 + fwidth(axle) * 16.0);
    const float groove = max(compact_tire_groove(chevron, .092, chevron_pixel),
        tread_band * compact_tire_groove(circumferential + .5, .086, max(.01, fwidth(circumferential))));
    const float sidewall = smoothstep(.064, .082, abs(axle));
    const float bead = sidewall * (1.0 - smoothstep(.0007, .0024 + fwidth(radius), abs(radius - .243)));
    const float shoulder = sidewall * (1.0 - smoothstep(.0010, .0028 + fwidth(radius), abs(radius - .281)));
    const float relief = (.0010 * (bead + shoulder) - .0018 * tread * groove);
    const float3 normal = normalize(input.world_normal);
    const float3 dx = ddx(input.world_position), dy = ddy(input.world_position);
    const float3 slope_x = cross(dy, normal), slope_y = cross(normal, dx);
    const float area = dot(dx, slope_x);
    const float3 gradient = (slope_x * ddx(relief) + slope_y * ddy(relief)) * sign(area) / max(abs(area), 1e-12);
    base.rgb *= (1.0 + .13 * (bead + shoulder)) * (1.0 - .46 * tread * groove);
    orm.g = lerp(.73, .94, saturate(tread * groove + .19 * sidewall));
    return vice_shade_surface(input, base, orm, normalize(normal - gradient));
}

float4 crashout_compact_fs(VertexOut input) : SV_Target0 {
    float4 orm = orm_texture.Sample(material_sampler, input.uv);
    const uint swatch = (uint)(input.uv.x * compact_swatch_count);
    float4 base = vice_sample_base_color(input);
    if (swatch == compact_leather_swatch || swatch == compact_interior_swatch) {
        return compact_cabin_surface(input, orm, base, swatch == compact_leather_swatch);
    }
    if (swatch == compact_tire_swatch) {
        return compact_tire_surface(input, orm, base);
    }
    const float3 view = normalize(camera_position.xyz - input.world_position);
    const float3 normal = normalize(input.world_normal);
    const float3 eye = compact_camera_in_model();
    const bool inside = abs(eye.x) < .66 && eye.y > .12 && eye.y < .89 && eye.z > -1.29 && eye.z < .34;
    if (inside && swatch == compact_paint_swatch && input.model_position.y > .32 &&
        input.model_position.z < .80 && dot(normal,view) < 0.0) {
        orm = float4(1,.93,0,1);
        base.rgb = float3(.083,.072,.055);
        input.world_normal = -normal;
        return compact_cabin_surface(input, orm, base, false);
    }
    if (swatch == compact_paint_swatch || swatch == compact_trim_paint_swatch) {
        return vice_shade_coated_surface(input, base, orm, normal, .84, .112);
    }
    float4 color = vice_shade_surface(input, base, orm, normal);
    if (swatch == compact_instrument_mark || swatch == compact_instrument_needle)
        color.rgb += base.rgb * .14;
    if (swatch == compact_daytime_lamp)
        color.rgb += base.rgb * .62;
    return color;
}

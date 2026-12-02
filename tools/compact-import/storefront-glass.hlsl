float4 crashout_storefront_glass_fs(VertexOut input) : SV_Target0 {
    const float3 view = normalize(camera_position.xyz - input.world_position);
    float3 normal = vice_surface_normal(input);
    normal *= dot(normal, view) < 0.0 ? -1.0 : 1.0;
    const float facing = saturate(dot(normal, view));
    const float grazing = 1.0 - facing;
    const float fresnel = .04 + .96 * grazing * grazing * grazing * grazing * grazing;
    const float4 base = vice_sample_base_color(input);
    const float4 orm = orm_texture.Sample(material_sampler, input.uv);

    // The blend weight supplies the dielectric Fresnel term. Shade the
    // reflection lobe with a near-white specular response to avoid applying
    // that term twice. Uncovered color comes from the actual scene behind it.
    float4 reflected = vice_shade_surface(input, base, orm, normal);
    reflected.a = lerp(fresnel, 1.0, base.a);
    return reflected;
}

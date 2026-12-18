#pragma once

#include <vice/runtime/module_api.hpp>

// Only radio sources authored as non-physical render meshes may follow a vehicle.
// Control order matters: never start an emitter if the pose update failed.
namespace crashout::radio {
using namespace vice::runtime::module;
inline Result tune_emitter(Context &ctx, EntityId source, const RenderMeshPose &pose,
                           float gain, bool playing, bool restart = false) noexcept {
    const auto moved = ctx.set_render_mesh_pose(source, pose);
    if (moved != Result::success) return moved;
    return ctx.control_audio(source, gain, 1.0F, playing, restart);
}
}

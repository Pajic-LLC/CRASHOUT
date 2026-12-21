// Drive the production tuner through the VICE module ABI without an audio device.
#include <cassert>
#include <string_view>
#include "../game/game.cpp"

// The macOS gamepad adapter includes the Objective-C type named id.
namespace {
constexpr EntityId radio_entity(unsigned n) { return id(n); }
}

static AudioSnapshot speakers[4];
static unsigned count;
static std::string_view label;

static unsigned index_of(EntityId entity) {
    for (unsigned i=0; i<4; ++i)
        if (same_entity(entity,radio_entity(8420+i))) return i;
    return 4;
}

int main() {
    HostApi api;
    api.log = [](void*,LogLevel,const char* message) noexcept {label=message;};
    api.read_audio = [](void*,EntityId entity,AudioSnapshot* out) noexcept {
        if (same_entity(entity,radio_entity(1))) return Result::success;
        unsigned i=index_of(entity);
        if (i>=count) return Result::unavailable;
        *out=speakers[i];
        return Result::success;
    };
    api.control_audio = [](void*,EntityId entity,float gain,float pitch,
                           std::uint32_t playing,std::uint32_t restart) noexcept {
        if (same_entity(entity,radio_entity(2))) return Result::success;
        unsigned i=index_of(entity);
        assert(i<count && !restart && pitch==1.F);
        speakers[i].gain=gain;
        speakers[i].playing=playing;
        return Result::success;
    };
    api.set_render_mesh_pose = [](void*,EntityId entity,const RenderMeshPose* pose) noexcept {
        assert(index_of(entity)<count && std::abs(pose->position[2]-9.38F)<1e-5F);
        return Result::success;
    };
    Context context(&api);
    EntitySnapshot car;
    car.rotation[3]=1;
    car.position[2]=9;
    CharacterSnapshot motion;
    ArcadeAudio radio;
    auto settle = [&](unsigned selected,bool seated) {
        for (int frame=0; frame<90; ++frame)
            radio.update(context,radio_entity(1),car,motion,seated,1.F/60);
        for (unsigned i=0; i<count; ++i) {
            assert(speakers[i].playing==(i==selected));
            float target=selected==i ? (seated ? .85F : .22F) : 0.F;
            assert(std::abs(speakers[i].gain-target)<.0001F);
        }
    };
    const char* names[]{"Drift FM","Citrus FM","Relay FM","Marea FM"};
    for (auto n: {4U,2U,0U}) {
        count=n;
        radio.initialize(context,radio_entity(1));
        for (unsigned i=0; i<count; ++i) {
            radio.next_station(context);
            assert(label==names[i]);
            radio.update(context,radio_entity(1),car,motion,true,1.F/60);
            if (i) assert(speakers[i-1].playing && speakers[i].playing);
            settle(i,true);
            radio.initialize(context,radio_entity(1));
            settle(i,false);
        }
        radio.next_station(context);
        assert(label=="Radio off");
        settle(4,false);
    }
}

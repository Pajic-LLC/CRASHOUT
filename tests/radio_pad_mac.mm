// macOS: clang++ -std=c++20 tests/radio_pad_mac.mm -framework Foundation -framework GameController -o /tmp/radio-pad-test
// Enters the shipping bridge with writable Apple extended-gamepad snapshots;
// does not simulate Bluetooth/USB or pretend a physical pad was present.
#import <Foundation/Foundation.h>
#import <GameController/GameController.h>
#include "../game/radio_pad.hpp"
#include <cstdio>
#include <cstdlib>
#define CHECK(x) do { if (!(x)) { std::fprintf(stderr,"line %d: %s\n",__LINE__,#x); std::abort(); } } while (false)
int main() {
  @autoreleasepool {
    using namespace crashout_radio_native;
    pad_detail::Apple api;
    CHECK(api.ready());
    GCController* a=[GCController controllerWithExtendedGamepad];
    GCController* b=[GCController controllerWithExtendedGamepad];
    CHECK(a!=nil && b!=nil && a!=b);
    CHECK(!api.readList(@[]).connected);
    Pad p=api.readList(@[a]);
    CHECK(p.connected && !p.hold && !p.cancel && p.x==0 && p.y==0);
    [a.extendedGamepad.dpad setValueForXAxis:-1.f yAxis:0.f];
    [a.extendedGamepad.rightThumbstick setValueForXAxis:.5f yAxis:-.75f];
    p=api.readList(@[b,a]); // ordering changes while held must not retune
    CHECK(p.connected && p.hold && !p.cancel && p.x>.45f && p.y<-.7f);
    [a.extendedGamepad.buttonB setValue:1.f];
    p=api.readList(@[a]);
    CHECK(p.hold && p.cancel && !p.off);
    [a.extendedGamepad.buttonX setValue:1.f];
    CHECK(api.readList(@[a]).off);
    [a.extendedGamepad.buttonX setValue:0.f];
    CHECK(!api.readList(@[a]).off);
    [a.extendedGamepad.buttonB setValue:0];
    [a.extendedGamepad.dpad setValueForXAxis:0.f yAxis:0.f];
    [a.extendedGamepad.rightThumbstick setValueForXAxis:-1.f yAxis:1.f];
    p=api.readList(@[a]);
    CHECK(p.connected && !p.hold && !p.cancel && p.x<-.9f && p.y>.9f);
    [a.extendedGamepad.dpad setValueForXAxis:-1.f yAxis:0.f];
    CHECK(api.readList(@[a,b]).hold);
    CHECK(!api.readList(@[b]).connected); // gap signals cancel, not commit
    p=api.readList(@[b]);
    CHECK(p.connected && !p.hold);
    CHECK(!api.readList(@[]).connected);
    std::printf("raw radio input verified with Apple GC snapshots. Live connected=%d\n",int(poll().connected));
  }
}

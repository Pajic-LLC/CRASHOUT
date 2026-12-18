// Windows CI: cl /std:c++20 /EHsc tests/radio_pad_windows.cpp && radio_pad_windows.exe
#include "../game/radio_pad.hpp"
#include <cstdio>
#include <cstdlib>
#define CHECK(x) do { if (!(x)) { std::fprintf(stderr,"line %d: %s\n",__LINE__,#x); std::abort(); } } while (false)
#ifdef _WIN32
namespace {
bool present[XUSER_MAX_COUNT]{};
XINPUT_GAMEPAD controls[XUSER_MAX_COUNT]{};
DWORD WINAPI fakeState(DWORD port, XINPUT_STATE* out) {
    if (!present[port]) return ERROR_DEVICE_NOT_CONNECTED;
    out->Gamepad=controls[port];
    return ERROR_SUCCESS;
}
}
int main() {
    using namespace crashout_radio_native;
    pad_detail::Windows device;
    CHECK(device.state); // real system DLL and correct export, no physical pad needed
    device.state=fakeState;
    CHECK(!device.sample().connected);
    device.nextScan={};
    present[2]=true;
    Pad p=device.sample();
    CHECK(p.connected && !p.hold && !p.cancel && p.x==0 && p.y==0);
    present[0]=true; // no slot switching during an active gesture
    controls[2].wButtons=XINPUT_GAMEPAD_DPAD_LEFT;
    controls[2].sThumbRX=32767;
    controls[2].sThumbRY=-32768;
    p=device.sample();
    CHECK(p.connected && p.hold && !p.cancel && p.x==1 && p.y==-1);
    controls[2].wButtons|=XINPUT_GAMEPAD_B;
    CHECK(device.sample().cancel && !device.sample().off);
    controls[2].wButtons|=XINPUT_GAMEPAD_X;
    CHECK(device.sample().off);
    controls[2].wButtons=0;
    controls[2].sThumbRX=-32768;
    controls[2].sThumbRY=32767;
    p=device.sample();
    CHECK(p.connected && !p.hold && !p.cancel && !p.off && p.x==-1 && p.y==1);
    controls[2].wButtons=XINPUT_GAMEPAD_DPAD_LEFT;
    CHECK(device.sample().hold);
    present[2]=false;
    CHECK(!device.sample().connected);
    CHECK(device.sample().connected);
    std::printf("radio pad XInput state regression passed; live connected=%d\n",int(poll().connected));
}
#else
int main() { return 0; }  // XInput test requires Windows
#endif

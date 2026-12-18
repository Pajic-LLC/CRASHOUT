// Game-owned poller for the vehicle radio. No VICE ABI, new link dependency,
// pairing UI, haptics, or global input handler. Poll on the game frame thread.
#pragma once

#if defined(__APPLE__)
#include <dlfcn.h>
#include <objc/objc.h>
#include <cstddef>
#elif defined(_WIN32)
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <xinput.h>
#include <initializer_list>
#include <chrono>
#include <bit>
#endif

namespace crashout_radio_native {

struct Pad {
    bool connected = false, hold = false, cancel = false;
    float x = 0, y = 0; // right stick: right/up positive
    bool off = false; // west face button / Xbox X, explicit OFF while holding
};

#if defined(__APPLE__)
namespace pad_detail {
struct Apple {
    // Only use public framework APIs. The stock game target builds as C++ and
    // links neither GameController nor libobjc; keep that contract unchanged.
    void* framework = dlopen("/System/Library/Frameworks/GameController.framework/GameController", RTLD_LAZY | RTLD_LOCAL);
    void* runtime = dlopen("/usr/lib/libobjc.A.dylib", RTLD_LAZY | RTLD_LOCAL);
    using ClassFor = Class (*)(const char*);
    using Selector = SEL (*)(const char*);
    ClassFor cls = runtime ? reinterpret_cast<ClassFor>(dlsym(runtime, "objc_getClass")) : nullptr;
    Selector selector = runtime ? reinterpret_cast<Selector>(dlsym(runtime, "sel_registerName")) : nullptr;
    void* send = runtime ? dlsym(runtime, "objc_msgSend") : nullptr;
    Class gc = framework && cls ? cls("GCController") : nullptr;
    Class pool = cls ? cls("NSAutoreleasePool") : nullptr;
    SEL sel(const char* name) const { return selector ? selector(name) : nullptr; }
    SEL controllers=sel("controllers"), count=sel("count"), at=sel("objectAtIndex:"),
        profile=sel("extendedGamepad"), dpad=sel("dpad"), left=sel("left"),
        b=sel("buttonB"), off=sel("buttonX"), right=sel("rightThumbstick"), xx=sel("xAxis"), yy=sel("yAxis"),
        value=sel("value"), pressed=sel("isPressed"), fresh=sel("new"), drain=sel("drain"),
        retain=sel("retain"), release=sel("release");

    template<class R, class... A> R message(id target, SEL method, A... args) const {
        return reinterpret_cast<R (*)(id, SEL, A...)>(send)(target, method, args...);
    }
    bool ready() const { return gc && pool && selector && send; }

    Pad read(id pad) const {
        if (!pad) return {};
        id stick = message<id>(pad,right);
        return {true, message<BOOL>(message<id>(message<id>(pad,dpad),left),pressed) != NO,
                message<BOOL>(message<id>(pad,b),pressed) != NO,
                message<float>(message<id>(stick,xx),value),message<float>(message<id>(stick,yy),value),
                message<BOOL>(message<id>(pad,off),pressed) != NO};
    }

    id bound = nullptr;
    // Keep one device throughout a gesture. Never turn removal/replacement into
    // an apparent trigger release; the game cancels on connected=false.
    Pad readList(id list) {
        id first = nullptr;
        const auto n = message<std::size_t>(list,count);
        for (std::size_t i=0; i<n; ++i) {
            id c = message<id>(list,at,i);
            if (!first && message<id>(c,profile)) first=c;
            if (bound && c==bound) return read(message<id>(c,profile));
        }
        if (bound) {
            message<void>(bound,release);
            bound=nullptr;
            return {};
        }
        if (!first) return {};
        bound=message<id>(first,retain);
        return read(message<id>(bound,profile));
    }
    Pad sample() {
        if (!ready()) return {};
        id scope = message<id>(reinterpret_cast<id>(pool),fresh);
        Pad p = readList(message<id>(reinterpret_cast<id>(gc),controllers));
        message<void>(scope,drain);
        return p;
    }
    ~Apple() {
        if (bound) message<void>(bound,release);
        if (framework) dlclose(framework);
        if (runtime) dlclose(runtime);
    }
};
} // namespace pad_detail
inline Pad poll() { static pad_detail::Apple device; return device.sample(); }

#elif defined(_WIN32)
namespace pad_detail {
struct Windows {
    // Prefer the system XInput version; never load DLLs from a game/working directory.
    HMODULE lib = nullptr;
    using GetState = DWORD (WINAPI *)(DWORD, XINPUT_STATE*);
    GetState state = nullptr;
    DWORD bound = XUSER_MAX_COUNT;
    std::chrono::steady_clock::time_point nextScan{};
    Windows() {
        for (auto name : {L"xinput1_4.dll", L"xinput9_1_0.dll"}) {
            lib=LoadLibraryExW(name,nullptr,LOAD_LIBRARY_SEARCH_SYSTEM32);
            if (!lib) continue;
            state=std::bit_cast<GetState>(GetProcAddress(lib,"XInputGetState"));
            if (state) break;
            FreeLibrary(lib);
            lib=nullptr;
        }
    }
    ~Windows() { if (lib) FreeLibrary(lib); }
    static float axis(SHORT v) { return v < 0 ? static_cast<float>(v)/32768.f : static_cast<float>(v)/32767.f; }
    static Pad read(const XINPUT_GAMEPAD& g) {
        return {true,(g.wButtons & XINPUT_GAMEPAD_DPAD_LEFT)!=0,(g.wButtons & XINPUT_GAMEPAD_B)!=0,
                axis(g.sThumbRX),axis(g.sThumbRY),(g.wButtons & XINPUT_GAMEPAD_X)!=0};
    }
    Pad sample() {
        if (!state) return {};
        XINPUT_STATE s{};
        if (bound!=XUSER_MAX_COUNT) {
            if (state(bound,&s)==ERROR_SUCCESS) return read(s.Gamepad);
            bound=XUSER_MAX_COUNT;
            nextScan={};
            return {};
        }
        const auto now=std::chrono::steady_clock::now();
        if (now<nextScan) return {};
        nextScan=now+std::chrono::milliseconds(400);
        for (DWORD i=0;i<XUSER_MAX_COUNT;++i) {
            if (state(i,&s)==ERROR_SUCCESS) { bound=i; return read(s.Gamepad); }
        }
        return {};
    }
};
} // namespace pad_detail
inline Pad poll() { static pad_detail::Windows device; return device.sample(); }
#else
inline Pad poll() { return {}; }
#endif
} // namespace crashout_radio_native

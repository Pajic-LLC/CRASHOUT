// Optional size-versioned VICE focus effect. Stock SDKs still build and play the wheel.
#pragma once
#include <cstddef>
#include <type_traits>
#include <utility>
namespace crashout_radio {
template<class Frame,class=void> struct supports_focus : std::false_type {};
template<class Frame> struct supports_focus<Frame,std::void_t<
  decltype(std::declval<Frame&>().offline_focus_available),
  decltype(std::declval<Frame&>().offline_focus_held),
  decltype(std::declval<Frame&>().background_blur_pixels)>> : std::true_type {};
template<class Frame>
void request_focus(Frame &frame,bool held) noexcept {
  if constexpr(supports_focus<Frame>::value) {
    static_assert(std::is_standard_layout_v<Frame>);
    if(frame.size < offsetof(Frame,background_blur_pixels)+sizeof(frame.background_blur_pixels))return;
    // Only the explicitly local standalone host grants the capability.
    const bool active=held&&frame.offline_focus_available==1;
    frame.offline_focus_held=active?1U:0U;
    frame.background_blur_pixels=active?3.25F:0.0F;
  }
}
}

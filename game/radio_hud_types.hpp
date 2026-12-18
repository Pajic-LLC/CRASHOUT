#pragma once

namespace crashout_radio_native {
struct Slot {
  const char *name = "";
  const unsigned char *png = nullptr;
  unsigned png_bytes = 0;
  bool available = false;
};
struct View {
  bool visible = false;
  int tuned = -1, hover = -1;
  const char *title = "", *artist = "";
  Slot slots[8]{};
};
} // namespace crashout_radio_native

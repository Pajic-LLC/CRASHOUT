#include "../game/radio_wheel.hpp"
#include "../game/radio_catalog.generated.hpp"
#include <cassert>
#include <limits>
struct Deck {
  int station=0;
  bool available(int s) const {return s>=0 && s<8 && crashout_radio_catalog::slots[s].count!=0;}
  void select(int s) {station=s;}
};
int main() {
  using namespace crashout_radio;
  Deck d; Wheel w; w.begin(Owner::pad,d.station);
  w.aim(1,0,d); assert(w.hover==2 && d.station==0);
  w.finish(Owner::keyboard,d); assert(w.active() && d.station==0);
  w.finish(Owner::pad,d); assert(!w.active() && d.station==2);
  w.begin(Owner::pad,2); w.aim(-1,0,d); w.cancel(); assert(d.station==2);
  w.begin(Owner::pad,2); w.aim(0,1,d); w.aim(1,1,d); w.finish(Owner::pad,d); assert(d.station==2);
  w.begin(Owner::pad,2); w.aim(.1f,.1f,d); w.aim(std::numeric_limits<float>::infinity(),1,d); assert(w.hover==2);
  w.choose_off(); w.finish(Owner::pad,d); assert(d.station==-1);
  w.begin(Owner::keyboard,-1); w.cycle(d,1); w.finish(Owner::keyboard,d); assert(d.station==0);
}

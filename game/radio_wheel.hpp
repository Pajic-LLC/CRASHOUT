// Game-owned state only. Coordinates: up is +y, clockwise slot 0..7 from 12 o'clock.
#pragma once
#include <algorithm>
#include <cmath>
namespace crashout_radio {
enum class Owner { none,keyboard,pad };
class Wheel {
 public:
  static constexpr int off=-1;
  Owner owner=Owner::none;int hover=off;
  bool active() const {return owner!=Owner::none;}
  void begin(Owner input,int tuned) {if(!active()){owner=input;hover=tuned;sector_=-1;over_blank_=false;mx_=my_=0;}}
  void cancel(){owner=Owner::none;sector_=-1;}
  template<class Audio> void finish(Owner input,Audio& audio) {
    if(owner==input){if(!over_blank_ && (hover==off||audio.available(hover))) audio.select(hover);cancel();}
  }
  void choose_off(){hover=off;sector_=-1;over_blank_=false;}
  template<class Audio> void cycle(const Audio& audio,int delta){
    for(int i=1;i<=8;++i){int slot=((hover<0?(delta>0?-1:0):hover)+delta*i+16)%8;
      if(audio.available(slot)){hover=slot;sector_=slot;over_blank_=false;return;}}
  }
  template<class Audio> void aim(float x,float y,const Audio& audio,float dead=.48F){
    if(!std::isfinite(x)||!std::isfinite(y)||std::hypot(x,y)<dead)return;
    constexpr float pi=3.14159265F,step=pi/4;
    float angle=std::atan2(x,y);
    if(sector_>=0 && std::abs(std::remainder(angle-step*sector_,2*pi))<step*.59F)return;
    sector_=(static_cast<int>(std::floor(angle/step+.5F))+8)%8;
    // A reserved wedge never silently tunes another station.
    over_blank_=!audio.available(sector_);
    if(!over_blank_)hover=sector_;
  }
  template<class Audio> void mouse(float dx,float dy,const Audio& audio){
    mx_=std::clamp(mx_+dx,-140.F,140.F);my_=std::clamp(my_-dy,-140.F,140.F);
    aim(mx_,my_,audio,12);
  }
 private:
  int sector_=-1;bool over_blank_=false;float mx_=0,my_=0;
};
}

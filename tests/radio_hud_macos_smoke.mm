// From project root: clang++ -std=c++20 -framework AppKit -framework QuartzCore
//   tests/radio_hud_macos_smoke.mm -o /tmp/radio-hud-smoke
// Pass output PNG followed by the four PNG logos (the preview is not an in-game capture).
#import <AppKit/AppKit.h>
#import <QuartzCore/QuartzCore.h>
#include "../game/radio_hud.hpp"
#include <array>
#include <fstream>
#include <iterator>
#include <vector>
#include <cstdio>
#include <cstdlib>
using namespace crashout_radio_native;
void require(bool ok, const char *s){if(!ok){std::fprintf(stderr,"%s\n",s);std::exit(2);}}
int main(int argc,char **argv){@autoreleasepool{
  if(argc!=6){std::fprintf(stderr,"usage: radio-hud-smoke output.png logo1.png logo2.png logo3.png logo4.png\n");return 1;}
  View v; v.visible=true; v.tuned=0;v.hover=2;v.title="After the Drawbridge";v.artist="CRASHOUT Original Score";
  std::array<std::vector<unsigned char>,4> bytes;
  const char *names[]={"Drift FM","Citrus FM","Relay FM","Marea FM"};
  for(int i=0;i<4;i++){std::ifstream f(argv[2+i],std::ios::binary);
    bytes[i]={std::istreambuf_iterator<char>(f),{}};require(!bytes[i].empty(),"missing logo");
    v.slots[i*2]={names[i],bytes[i].data(),unsigned(bytes[i].size()),true};}
  CGImageRef image=hud_detail::render(v,800);require(image&&CGImageGetWidth(image)==800,"render");
  // Every cached inactive logo must actually be gray, not just translucent.
  for(const auto &logo:hud_detail::logos()){
    if(!logo.gray)continue;
    auto w=CGImageGetWidth(logo.gray), h=CGImageGetHeight(logo.gray);
    auto cs=CGColorSpaceCreateDeviceRGB();
    auto grayCtx=CGBitmapContextCreate(nullptr,w,h,8,w*4,cs,CGBitmapInfo(kCGImageAlphaPremultipliedLast)|CGBitmapInfo(kCGBitmapByteOrder32Big));
    CGColorSpaceRelease(cs);require(grayCtx,"gray logo verification bitmap");
    CGContextDrawImage(grayCtx,CGRectMake(0,0,w,h),logo.gray);
    auto *px=static_cast<unsigned char*>(CGBitmapContextGetData(grayCtx));
    for(size_t i=0;i<w*h*4;i+=4)require(px[i]==px[i+1]&&px[i+1]==px[i+2],"inactive logo has color");
    CGContextRelease(grayCtx);
  }
  require(hud_detail::logos()[0].rgb&&hud_detail::logos()[2].gray,"logo decode");
  // A disabled slot cannot render a supplied name or logo, even if populated.
  View empty=v;empty.slots[7]=v.slots[2];empty.slots[7].available=false;
  auto emptyIm=hud_detail::render(empty,800);
  auto before=CGDataProviderCopyData(CGImageGetDataProvider(image));
  auto after=CGDataProviderCopyData(CGImageGetDataProvider(emptyIm));
  require(CFEqual(before,after),"disabled slot rendered content");
  CFRelease(before);CFRelease(after);CGImageRelease(emptyIm);
  NSURL *file=[NSURL fileURLWithPath:[NSString stringWithUTF8String:argv[1]]];
  CGImageDestinationRef dst=CGImageDestinationCreateWithURL((__bridge CFURLRef)file,CFSTR("public.png"),1,nullptr);
  require(dst,"png destination");CGImageDestinationAddImage(dst,image,nullptr);require(CGImageDestinationFinalize(dst),"png encode");CFRelease(dst);CGImageRelease(image);
  // VICE's standalone game has an NSWindow/content view hosting a CAMetalLayer.
  // Exercise that identical geometry without opening or capturing other apps.
  CALayer *host=[CAMetalLayer layer];host.bounds=CGRectMake(0,0,900,700);
  hud_detail::attach(host,v,2);require(host.sublayers.count==1,"overlay attached");
  CALayer *hud=host.sublayers.firstObject;require(hud.contents!=nil,"overlay has pixels");
  require(std::abs(hud.frame.size.width-588)<1,"first frame size");
  id original=hud.contents;hud_detail::attach(host,v,2);require(hud.contents==original,"unexpected redraw");
  v.tuned=2;hud_detail::attach(host,v,2);require(hud.contents!=original,"selection update");
  require(host.sublayers.count==1,"duplicate layers");
  host.bounds=CGRectMake(0,0,420,300);hud_detail::attach(host,v,2);require(std::abs(hud.frame.size.width-252)<1,"resize");
  v.visible=false;present(v);require(host.sublayers.count==0,"hide detaches");
  shutdown();shutdown();std::puts("HUD native render, attach, cache, tune, resize, hide, and unload: passed");return 0;
}}

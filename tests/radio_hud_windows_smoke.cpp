// Native Windows: cl /nologo /std:c++20 /EHsc tests/radio_hud_windows_smoke.cpp
// Run without arguments for deterministic raster checks. Pass --window on an
// interactive desktop to additionally verify ownership, focus, and lifecycle.
#include "../game/radio_hud_win32.hpp"
#include <cstdio>
#include <cstdlib>
#include <cstring>
using namespace crashout_radio_native;
static const unsigned char png[] = {137,80,78,71,13,10,26,10,0,0,0,13,73,72,68,82,0,0,0,16,0,0,0,16,8,6,0,0,0,31,243,255,97,0,0,0,25,73,68,65,84,120,156,99,248,32,34,242,159,18,204,48,106,192,168,1,163,6,12,23,3,0,229,50,23,31,68,231,77,21,0,0,0,0,73,69,78,68,174,66,96,130};
static int fail(const char*why){std::fprintf(stderr,"%s\n",why);return 1;}
int main(int argc,char** argv){
  Gdiplus::GdiplusStartupInput params;ULONG_PTR token{};
  if(Gdiplus::GdiplusStartup(&token,&params,nullptr)!=Gdiplus::Ok)return fail("gdiplus startup");
  View v{};v.visible=true;v.tuned=0;v.hover=1;v.title="Night Drive";v.artist="Test Artist";
  v.slots[0]={"Station A",png,sizeof(png),true};v.slots[1]={"Station B",png,sizeof(png),true};
  bool pixels=false;{
    Gdiplus::Bitmap b(640,640,PixelFormat32bppPARGB);{
      Gdiplus::Graphics g(&b);winhud::paint(g,v,640);g.Flush(Gdiplus::FlushIntentionSync);
    }
    Gdiplus::Color a,i,empty,corner;b.GetPixel(320,85,&a);b.GetPixel(480,151,&i);b.GetPixel(546,320,&empty);b.GetPixel(2,2,&corner);
    pixels=a.GetAlpha()>245&&a.GetRed()>180&&a.GetGreen()<60&&i.GetAlpha()>245&&
      std::abs(int(i.GetRed())-int(i.GetGreen()))<3&&std::abs(int(i.GetRed())-int(i.GetBlue()))<3&&
      i.GetRed()>20&&i.GetRed()<110&&empty.GetRed()<55&&corner.GetAlpha()==0;
    Gdiplus::Color hub,live,blank;b.GetPixel(216,328,&hub);b.GetPixel(527,151,&live);b.GetPixel(166,166,&blank);
    pixels=pixels&&hub.GetAlpha()>165&&hub.GetAlpha()<205&&live.GetAlpha()>110&&live.GetAlpha()<165&&
      blank.GetAlpha()>52&&blank.GetAlpha()<92;
    if(!pixels)std::fprintf(stderr,"pixel ARGB: active=%08lx inactive=%08lx empty=%08lx corner=%08lx\n",a.GetValue(),i.GetValue(),empty.GetValue(),corner.GetValue());
  }
  Gdiplus::GdiplusShutdown(token);if(!pixels)return fail("wheel raster mismatch");
  if(argc>1&&!std::strcmp(argv[1],"--window")){
    WNDCLASSW wc{};wc.hInstance=GetModuleHandleW(nullptr);wc.lpfnWndProc=DefWindowProcW;wc.lpszClassName=L"VICE.PlatformWindow";
    if(!RegisterClassW(&wc))return fail("register host");
    HWND host=CreateWindowW(wc.lpszClassName,L"Radio HUD test",WS_OVERLAPPEDWINDOW|WS_VISIBLE,10,10,800,640,nullptr,nullptr,wc.hInstance,nullptr);
    if(!host||!SetForegroundWindow(host)||GetForegroundWindow()!=host)return fail("interactive desktop required for --window");
    present(v);HWND overlay=winhud::state().popup;
    auto flags=overlay?GetWindowLongPtrW(overlay,GWL_EXSTYLE):0;
    const LONG_PTR required=WS_EX_LAYERED|WS_EX_TRANSPARENT|WS_EX_NOACTIVATE;
    bool ok=overlay&&GetWindow(overlay,GW_OWNER)==host&&IsWindowVisible(overlay)&&GetForegroundWindow()==host&&(flags&required)==required;
    present(v);v.visible=false;present(v);ok=ok&&!IsWindow(overlay);shutdown();
    DestroyWindow(host);UnregisterClassW(wc.lpszClassName,wc.hInstance);if(!ok)return fail("window behavior");
  }
  std::puts("Windows radio HUD passed.");return 0;
}

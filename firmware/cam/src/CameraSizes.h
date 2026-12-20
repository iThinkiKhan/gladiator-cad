#pragma once
// 1.4.6: frame sizes the operator may choose, up to the sensor's own maximum (UXGA on the
// OV2640). Frame buffers are allocated for the largest size, so any listed size can be
// selected live; the choice is saved in NVS "masthead"/"framesize".
struct CameraSize {framesize_t size;const char *name;};
constexpr CameraSize cameraSizes[]={{FRAMESIZE_QQVGA,"QQVGA"},{FRAMESIZE_QVGA,"QVGA"},{FRAMESIZE_VGA,"VGA"},
  {FRAMESIZE_SVGA,"SVGA"},{FRAMESIZE_XGA,"XGA"},{FRAMESIZE_HD,"HD"},{FRAMESIZE_SXGA,"SXGA"},{FRAMESIZE_UXGA,"UXGA"}};
framesize_t cameraMaxSize=FRAMESIZE_UXGA; // Lowered in initCamera when the sensor reports a smaller maximum.
bool cameraSizeAllowed(int f){for(const auto &s:cameraSizes)if(s.size==f)return f<=cameraMaxSize;return false;}
const char *cameraSizeName(int f){for(const auto &s:cameraSizes)if(s.size==f)return s.name;return "OTHER";}
int cameraSizeFrom(const char *name){for(const auto &s:cameraSizes)if(!strcmp(s.name,name))return s.size;return -1;}
// Stream pacing: 1-30 frames per second, saved in NVS "masthead"/"maxfps". 15 matches 1.4.5.
std::atomic<uint8_t> streamMaxFps{15};

// wheel swipe|notch down|up : what two fingers on a trackpad send (the way, then the glide after it), or three notches of a wheel
#include <ApplicationServices/ApplicationServices.h>
#include <unistd.h>
static void put(int unit, int by, int phase, int glide) {
  CGEventRef e = CGEventCreateScrollWheelEvent2(NULL, unit, 1, by, 0, 0);
  if (phase || glide) {
    CGEventSetIntegerValueField(e, kCGScrollWheelEventIsContinuous, 1);
    CGEventSetIntegerValueField(e, kCGScrollWheelEventScrollPhase, phase);
    CGEventSetIntegerValueField(e, kCGScrollWheelEventMomentumPhase, glide);
  }
  CGEventPost(kCGHIDEventTap, e);
  CFRelease(e);
  usleep(16000);
}
int main(int n, char **a) {
  if (n < 3) return 2;
  int way = a[2][0] == 'u' ? 1 : -1, i;
  if (a[1][0] == 'n') { for (i = 0; i < 3; i++) { put(kCGScrollEventUnitLine, way * 3, 0, 0); usleep(60000); } return 0; }
  put(kCGScrollEventUnitPixel, 0, 128, 0);
  put(kCGScrollEventUnitPixel, way * 4, 1, 0);
  for (i = 0; i < 10; i++) put(kCGScrollEventUnitPixel, way * 24, 2, 0);
  put(kCGScrollEventUnitPixel, 0, 4, 0);
  for (i = 22; i > 0; i -= 2) put(kCGScrollEventUnitPixel, way * i, 0, i == 22 ? 1 : 2);
  put(kCGScrollEventUnitPixel, 0, 0, 3);
  return 0;
}

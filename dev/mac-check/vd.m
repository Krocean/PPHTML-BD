// vd WIDTH HEIGHT TWICE SECONDS : a second screen that no wire leads to (TWICE 1: with two dots to a point, as on a Retina screen). clang -fobjc-arc -framework Foundation -framework CoreGraphics
#import <Foundation/Foundation.h>
#import <CoreGraphics/CoreGraphics.h>
@interface CGVirtualDisplayDescriptor : NSObject
@property(strong) dispatch_queue_t queue; @property(copy) NSString *name; @property unsigned int maxPixelsWide, maxPixelsHigh, productID, vendorID, serialNum; @property CGSize sizeInMillimeters; @property(copy) void (^terminationHandler)(id, id);
@end
@interface CGVirtualDisplayMode : NSObject
- (instancetype)initWithWidth:(unsigned int)w height:(unsigned int)h refreshRate:(double)r;
@end
@interface CGVirtualDisplaySettings : NSObject
@property(strong) NSArray *modes; @property unsigned int hiDPI;
@end
@interface CGVirtualDisplay : NSObject
@property(readonly) unsigned int displayID;
- (instancetype)initWithDescriptor:(CGVirtualDisplayDescriptor *)d;
- (BOOL)applySettings:(CGVirtualDisplaySettings *)s;
@end
static void rest(double s) { [[NSRunLoop mainRunLoop] runUntilDate:[NSDate dateWithTimeIntervalSinceNow:s]]; }
int main(int n, char **a) { @autoreleasepool {
  setbuf(stdout, NULL);
  unsigned int w = atoi(a[1]), h = atoi(a[2]), k = atoi(a[3]) + 1;
  CGVirtualDisplayDescriptor *d = [NSClassFromString(@"CGVirtualDisplayDescriptor") new];
  d.queue = dispatch_get_main_queue(); d.name = @"Projector"; d.maxPixelsWide = w * k; d.maxPixelsHigh = h * k; d.sizeInMillimeters = CGSizeMake(600, 600.0 * h / w); d.productID = 0x1234; d.vendorID = 0x3456; d.serialNum = 1;
  CGVirtualDisplay *v = [[NSClassFromString(@"CGVirtualDisplay") alloc] initWithDescriptor:d];
  CGVirtualDisplaySettings *s = [NSClassFromString(@"CGVirtualDisplaySettings") new]; Class M = NSClassFromString(@"CGVirtualDisplayMode");
  s.hiDPI = k > 1; NSMutableArray *m = [NSMutableArray arrayWithObject:[[M alloc] initWithWidth:w * k height:h * k refreshRate:60]];
  if (k > 1) [m addObject:[[M alloc] initWithWidth:w height:h refreshRate:60]];
  s.modes = m; printf("made %d, settings %d, id %u\n", v != nil, [v applySettings:s], v.displayID); rest(2);
  NSArray *all = CFBridgingRelease(CGDisplayCopyAllDisplayModes(v.displayID, (__bridge CFDictionaryRef)@{(__bridge id)kCGDisplayShowDuplicateLowResolutionModes: @YES}));
  for (id x in all) { CGDisplayModeRef o = (__bridge CGDisplayModeRef)x; printf("mode %zu x %zu of %zu x %zu\n", CGDisplayModeGetWidth(o), CGDisplayModeGetHeight(o), CGDisplayModeGetPixelWidth(o), CGDisplayModeGetPixelHeight(o));
    if (CGDisplayModeGetWidth(o) == w && CGDisplayModeGetHeight(o) == h && CGDisplayModeGetPixelWidth(o) == w * k) { printf("taken: %d\n", CGDisplaySetDisplayMode(v.displayID, o, NULL)); break; } }
  rest(1); CGRect r = CGDisplayBounds(v.displayID); CGDisplayModeRef o = CGDisplayCopyDisplayMode(v.displayID); printf("now %g,%g %g x %g, dots %zu, main %u, mirrors %u\n", r.origin.x, r.origin.y, r.size.width, r.size.height, o ? CGDisplayModeGetPixelWidth(o) : 0, CGMainDisplayID(), CGDisplayMirrorsDisplay(v.displayID));
  rest(atof(a[4])); return 0; } }

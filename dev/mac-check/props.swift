// props FILE... : what the system knows of a picture
import ImageIO
import Foundation
for p in CommandLine.arguments.dropFirst() {
  let s = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil)!
  print(p.split(separator: "/").last!, CGImageSourceCopyPropertiesAtIndex(s, 0, nil) ?? "nothing")
}

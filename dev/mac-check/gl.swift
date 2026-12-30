// gl FILE SECONDS: a page in a plain WKWebView of this machine, in a window of 1280 x 720 at the top left, to be photographed beside the same page in PowerPoint.
import Cocoa
import WebKit
let app = NSApplication.shared
app.setActivationPolicy(.regular)
let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1280, height: 720), styleMask: [.titled], backing: .buffered, defer: false)
let view = WKWebView(frame: window.contentView!.bounds)
window.contentView!.addSubview(view)
window.makeKeyAndOrderFront(nil)
app.activate(ignoringOtherApps: true)
view.loadHTMLString(try! String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8), baseURL: nil)
DispatchQueue.main.asyncAfter(deadline: .now() + Double(CommandLine.arguments[2])!) {
  view.evaluateJavaScript("document.getElementById('o').textContent + navigator.userAgent") { answer, error in print(answer ?? error ?? "nothing"); exit(0) }
}
app.run()

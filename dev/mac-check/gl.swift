// What does a plain WKWebView of this machine say about WebGL? (to compare with a page in PowerPoint)
import Cocoa
import WebKit
class Loaded: NSObject, WKNavigationDelegate {
  func webView(_ view: WKWebView, didFinish navigation: WKNavigation!) {
    DispatchQueue.main.asyncAfter(deadline: .now() + 2) {
      view.evaluateJavaScript("""
        ['webgl', 'webgl2'].map(k => { const g = document.createElement('canvas').getContext(k), d = g && g.getExtension('WEBGL_debug_renderer_info'); return k + ': ' + (g ? d ? g.getParameter(d.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER) : 'none'); }).join(' | ') + ' | gpu ' + !!navigator.gpu + ' | ' + navigator.userAgent
        """) { answer, error in print(answer ?? error ?? "nothing"); exit(0) }
    }
  }
}
let app = NSApplication.shared
app.setActivationPolicy(.regular)
let window = NSWindow(contentRect: NSRect(x: 100, y: 100, width: 400, height: 300), styleMask: [.titled], backing: .buffered, defer: false)
let view = WKWebView(frame: window.contentView!.bounds), loaded = Loaded()
view.navigationDelegate = loaded
window.contentView!.addSubview(view)
window.makeKeyAndOrderFront(nil)
view.loadHTMLString("<!doctype html><title>x</title>", baseURL: nil)
app.run()

// osascript -l JavaScript tap.js x y : a click of the mouse at a place of the 1280x720 picture, while the slide fills the screen of a show
ObjC.import('AppKit'); ObjC.import('CoreGraphics');
function run(argv) {
  const f = $.NSScreen.mainScreen.frame, W = Number(f.size.width), H = Number(f.size.height), k = Math.min(W / 1280, H / 720), X = (W - 1280 * k) / 2 + Number(argv[0]) * k, Y = (H - 720 * k) / 2 + Number(argv[1]) * k;
  const post = t => $.CGEventPost(0, $.CGEventCreateMouseEvent($(), t, { x: X, y: Y }, 0));   // (0: from the hardware, the left button) 5 moved, 1 down, 2 up
  post(5); delay(.2); post(1); delay(.07); post(2); return 'click at ' + X.toFixed(0) + ',' + Y.toFixed(0) + ' of ' + W + 'x' + H;
}

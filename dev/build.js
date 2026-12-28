// Builds the font tool that ships in assets/tools. The skill never needs Node: the tool runs in the browser of the build.
//   npm install && node build.js          assets/tools/fonttool.js
//   node build.js themes                  assets/kit/theme-*.css from the published tokens of the design systems (src/themes.js)
const esbuild = require("esbuild"), path = require("path");
const at = (...p) => path.join(__dirname, ...p);
const build = (from, to, more) => esbuild.build({ entryPoints: [at("src", from)], outfile: to, bundle: true, logLevel: "warning", ...more });
const node = { format: "cjs", platform: "node", target: "node18" };
(async () => {
  if (process.argv.includes("themes")) {
    await build("themes.js", at("out", "themes.cjs"), { ...node, loader: { ".css": "text" } });
    require("child_process").execFileSync(process.execPath, [at("out", "themes.cjs"), at("..", "assets", "kit")], { stdio: "inherit" });
    return;
  }
  const loader = { ".wasm": "base64" };
  await build("fonttool.js", at("..", "assets", "tools", "fonttool.js"), { format: "iife", globalName: "IHFont", platform: "browser", target: "es2020", minify: true, legalComments: "none", loader,
    banner: { js: "/* ppt-html build tool: HarfBuzz subsetter (harfbuzzjs, MIT) + pako (MIT). Runs in the browser of the build. */" } });
  await build("fonttool.js", at("out", "fonttool.cjs"), { ...node, loader });      // the same for fontpack.js
})().catch(e => { console.error(e); process.exit(1); });

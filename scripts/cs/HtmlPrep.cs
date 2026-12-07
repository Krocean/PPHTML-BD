using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;

// Prepares an HTML page for the browser control that PowerPoint hosts (the Internet Explorer 11 engine):
//  - one self-contained document (local style sheets, scripts, images and fonts are pulled in),
//  - CSS custom properties resolved when that can be done without changing the meaning,
//  - the small script blocks that connect the page to its host ("harness") added,
//  - a list of constructs the IE11 engine does not support.
// C# 5 only (compiled by Windows PowerShell's Add-Type).
namespace PptHtml
{
    public class Issue
    {
        public string Severity;   // "error" = will not work in IE11, "warn" = may behave differently
        public string Rule;
        public string Message;
        public string Snippet;
        public int Line;
        public string Lines = "";   // all line numbers where the rule fired in this block
        public int Count = 1;
        public string Where = "";   // set by the performance rules, which read the page as written: "source line 12" / "app.js line 3"
        public string File = "";    // performance rules: full path of the linked file the finding is in ("" = the page itself)
    }

    public class PrepResult
    {
        public string Html = "";
        public List<Issue> Issues = new List<Issue>();
        public List<string> Notes = new List<string>();
        public List<string> External = new List<string>();
        public List<string> Missing = new List<string>();
        public bool UsesViewportUnits;
        public long InlinedBytes;
        internal List<string[]> Pulled = new List<string[]>();   // local files the page links, for the performance rules: { name, "css" | "js", text, full path }
        internal string BaseUrl;                                 // <base href> that points to a web site: relative addresses are that site's
        internal List<string> Sprites = new List<string>();      // SVG files that <use> elements point into, put inside the page: { full path }
        internal List<string> SpriteMarkup = new List<string>();
        internal List<string> Unknown = new List<string>();      // files of a type that is not put inside the page (reported once each)
        internal int Depth;                                      // 1 = a page shown in an <iframe> of the page
        internal List<string[]> Files = new List<string[]>();    // files the page loads while it runs: { address as the page writes it, data URI }
        internal HashSet<string> FileKeys = new HashSet<string>(StringComparer.Ordinal);
        internal Dictionary<string, string> Tried = new Dictionary<string, string>(StringComparer.Ordinal);
        internal int FolderFiles; internal long FolderBytes;     // what came in through a folder ("icons/" + name + ".png")
        internal List<string[]> Modules = new List<string[]>();  // module files that scripts import: { name in the import map, data URI }
        internal Dictionary<string, string> ModuleNames = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
    }

    // A page between the steps of its preparation (Begin -> ApplyConversion -> Finish).
    public class PrepState
    {
        internal List<Seg> Segs;
        internal List<Seg> ScriptSegs = new List<Seg>(), StyleSegs = new List<Seg>();
        internal string Deferred = "";
        public PrepResult R = new PrepResult();
        public string[] Scripts = new string[0];        // inline JavaScript blocks, in page order
        public bool[] ScriptIsModule = new bool[0];
        public string[] Styles = new string[0];         // style sheets, in page order (media attributes written as @media)
        public string[] InlineStyles = new string[0];   // values of style attributes, in page order
        public string Doc = "";                         // the page with its files pulled in, before any conversion
        public bool NeedsJs, NeedsCss, OptOut;          // the rules found script syntax / CSS that IE11 lacks
        public bool Converted, ScriptsConverted;
        public string TableJson = "";
        public string[] Allow = new string[0];
        public string ExtraCss = "";                    // added in a style block of its own (embedded fonts)
        public bool Modern;                             // prepared for the modern engine (Begin)
        internal string Source = "";                    // the page as it was written (the performance rules read this)
        internal string BaseDir = "";                   // the folder of the page
    }

    class Seg
    {
        public int Kind;          // 0 markup, 1 comment, 2 script, 3 style
        public string Text;       // whole text (markup / comment) or inner content (script / style)
        public string Open;       // open tag for script / style
        public string Close;      // close tag for script / style
    }

    public static class HtmlPrep
    {
        const RegexOptions IC = RegexOptions.IgnoreCase | RegexOptions.CultureInvariant;
        public const string HeadOpen = "<!--ih:head-->", HeadClose = "<!--/ih:head-->";
        public const string TailOpen = "<!--ih:tail-->", TailClose = "<!--/ih:tail-->";
        const string XUa = "<meta http-equiv=\"X-UA-Compatible\" content=\"IE=edge\"><meta charset=\"utf-8\">";

        // ------------------------------------------------------------------ segments

        static readonly Regex SegRx = new Regex(@"<!--[\s\S]*?-->|<script\b[^>]*>[\s\S]*?</script\s*>|<style\b[^>]*>[\s\S]*?</style\s*>", IC);

        static List<Seg> Split(string html)
        {
            var list = new List<Seg>();
            int pos = 0;
            foreach (Match m in SegRx.Matches(html))
            {
                if (m.Index > pos) list.Add(new Seg { Kind = 0, Text = html.Substring(pos, m.Index - pos) });
                string t = m.Value;
                if (t.StartsWith("<!--")) list.Add(new Seg { Kind = 1, Text = t });
                else
                {
                    int gt = t.IndexOf('>');
                    int lt = t.LastIndexOf("</", StringComparison.Ordinal);
                    bool script = t.Length > 2 && (t[1] == 's' || t[1] == 'S') && (t[2] == 'c' || t[2] == 'C');
                    list.Add(new Seg { Kind = script ? 2 : 3, Open = t.Substring(0, gt + 1), Text = t.Substring(gt + 1, lt - gt - 1), Close = t.Substring(lt) });
                }
                pos = m.Index + m.Length;
            }
            if (pos < html.Length) list.Add(new Seg { Kind = 0, Text = html.Substring(pos) });
            return list;
        }

        static string Join(List<Seg> segs)
        {
            var sb = new StringBuilder();
            foreach (var s in segs)
            {
                if (s.Kind >= 2) { sb.Append(s.Open); sb.Append(s.Text); sb.Append(s.Close); }
                else sb.Append(s.Text);
            }
            return sb.ToString();
        }

        static string Attr(string tag, string name)
        {
            Match m = Regex.Match(tag, @"\s" + name + @"\s*=\s*(?:""([^""]*)""|'([^']*)'|([^\s>]+))", IC);
            if (!m.Success) return null;
            if (m.Groups[1].Success) return m.Groups[1].Value;
            if (m.Groups[2].Success) return m.Groups[2].Value;
            return m.Groups[3].Value;
        }

        // ------------------------------------------------------------------ local resources

        static bool IsExternal(string url) { return Regex.IsMatch(url, @"^\s*(https?:)?//", IC); }
        static bool IsInert(string url) { return Regex.IsMatch(url, @"^\s*(data:|#|javascript:|mailto:|tel:|about:|blob:|\{\{)", IC) || url.Trim().Length == 0; }

        static string LocalPath(string url, string baseDir)
        {
            string u = url.Trim();
            if (u.StartsWith("file:", StringComparison.OrdinalIgnoreCase)) { u = Regex.Replace(u, @"^file:/+", "", IC); }
            int q = u.IndexOfAny(new[] { '?', '#' });
            if (q >= 0) u = u.Substring(0, q);
            try { u = Uri.UnescapeDataString(u); } catch { }
            u = u.Replace('/', '\\');
            try
            {
                // "/assets/app.js" is an address from the root of a web site (what bundlers write by default). Here the
                // root is the folder of the page or one of the folders above it: the nearest one that has the file.
                if (u.Length > 1 && u[0] == '\\' && u[1] != '\\')
                {
                    string rest = u.TrimStart('\\'), dir = baseDir, first = null;
                    for (int up = 0; up < 6 && !string.IsNullOrEmpty(dir); up++)
                    {
                        string cand = Path.GetFullPath(Path.Combine(dir, rest));
                        if (first == null) first = cand;
                        if (File.Exists(cand)) return cand;
                        dir = Path.GetDirectoryName(dir);
                    }
                    string drive = Path.GetFullPath(u);
                    return File.Exists(drive) ? drive : first;
                }
                return Path.IsPathRooted(u) ? Path.GetFullPath(u) : Path.GetFullPath(Path.Combine(baseDir, u));
            }
            catch { return null; }
        }

        // An address that is not a file of this PC: a web address, or a relative one under a <base href> of a web site.
        static bool Remote(string url, PrepResult r)
        {
            if (IsExternal(url)) return true;
            return r.BaseUrl != null && !IsInert(url) && !Regex.IsMatch(url, @"^\s*(file:|[a-z]:[\\/])", IC);
        }

        static void NoteRemote(string url, PrepResult r)
        {
            string u = url.Trim();
            if (r.BaseUrl != null && !IsExternal(u)) u = r.BaseUrl.TrimEnd('/') + "/" + u.TrimStart('/');
            if (!r.External.Contains(u)) r.External.Add(u);
        }

        // true when the start tag has the attribute, with or without a value ("defer", "disabled")
        static bool HasFlag(string tag, string name)
        {
            string bare = Regex.Replace(tag, @"""[^""]*""|'[^']*'", "\"\"");
            return Regex.IsMatch(bare, @"\s" + name + @"(?=[\s=>/])", IC);
        }

        static string DropAttr(string tag, string name)
        {
            return Regex.Replace(tag, @"\s" + name + @"(?:\s*=\s*(?:""[^""]*""|'[^']*'|[^\s>]+))?(?=[\s>/])", "", IC);
        }

        static string Mime(string path)
        {
            switch (Path.GetExtension(path).ToLowerInvariant())
            {
                case ".png": case ".apng": return "image/png";
                case ".jpg": case ".jpeg": case ".jfif": case ".pjpeg": case ".pjp": return "image/jpeg";
                case ".avif": return "image/avif";
                case ".cur": return "image/x-icon";
                case ".gif": return "image/gif";
                case ".svg": return "image/svg+xml";
                case ".bmp": return "image/bmp";
                case ".ico": return "image/x-icon";
                case ".webp": return "image/webp";
                case ".woff": return "application/font-woff";
                case ".woff2": return "font/woff2";
                case ".ttf": return "application/x-font-ttf";
                case ".otf": return "application/x-font-opentype";
                case ".eot": return "application/vnd.ms-fontobject";
                case ".mp4": case ".m4v": return "video/mp4";
                case ".webm": return "video/webm";
                case ".ogv": return "video/ogg";
                case ".mov": return "video/quicktime";
                case ".mp3": return "audio/mpeg";
                case ".wav": return "audio/wav";
                case ".ogg": case ".oga": case ".opus": return "audio/ogg";
                case ".m4a": return "audio/mp4";
                case ".aac": return "audio/aac";
                case ".flac": return "audio/flac";
                case ".weba": return "audio/webm";
                case ".vtt": return "text/vtt";
                default: return null;
            }
        }

        // The encoding of the page when it is not UTF-8 (ReadPage sets it): files the page links that are not valid
        // UTF-8 are read with it, as a browser does. Without one, the code page of this PC.
        public static Encoding LinkedFallback;
        static readonly Encoding StrictUtf8 = new UTF8Encoding(false, true);

        static string ReadText(string path) { return ReadText(path, null); }

        // charset: what the page says about this file (<script charset>, <link charset>), or null
        static string ReadText(string path, string charset)
        {
            byte[] b = File.ReadAllBytes(path);
            if (b.Length >= 2 && b[0] == 0xFF && b[1] == 0xFE) return Encoding.Unicode.GetString(b, 2, b.Length - 2);
            if (b.Length >= 2 && b[0] == 0xFE && b[1] == 0xFF) return Encoding.BigEndianUnicode.GetString(b, 2, b.Length - 2);
            if (b.Length >= 3 && b[0] == 0xEF && b[1] == 0xBB && b[2] == 0xBF) return Encoding.UTF8.GetString(b, 3, b.Length - 3);
            if (string.IsNullOrEmpty(charset))
            {
                // a style sheet may name its encoding in its first line
                Match m = Regex.Match(Encoding.ASCII.GetString(b, 0, Math.Min(b.Length, 64)), @"^@charset\s+[""']([\w-]+)[""']", IC);
                if (m.Success) charset = m.Groups[1].Value;
            }
            if (!string.IsNullOrEmpty(charset))
            {
                string cs = charset.Trim().ToLowerInvariant();
                if (cs != "utf-8" && cs != "utf8") { try { return Encoding.GetEncoding(cs).GetString(b); } catch { } }
            }
            try { return StrictUtf8.GetString(b); }
            catch (ArgumentException) { }
            try { return (LinkedFallback ?? Encoding.Default).GetString(b); } catch { return Encoding.UTF8.GetString(b); }
        }

        // Decodes a page file: UTF-16 / UTF-8 by byte order mark, otherwise the charset the page declares, otherwise UTF-8.
        public static string ReadPage(string path)
        {
            byte[] b = File.ReadAllBytes(path);
            if (b.Length >= 2 && b[0] == 0xFF && b[1] == 0xFE) return Encoding.Unicode.GetString(b, 2, b.Length - 2);
            if (b.Length >= 2 && b[0] == 0xFE && b[1] == 0xFF) return Encoding.BigEndianUnicode.GetString(b, 2, b.Length - 2);
            if (b.Length >= 3 && b[0] == 0xEF && b[1] == 0xBB && b[2] == 0xBF) return Encoding.UTF8.GetString(b, 3, b.Length - 3);
            LinkedFallback = null;
            string head = Encoding.ASCII.GetString(b, 0, Math.Min(b.Length, 4096));
            Match m = Regex.Match(head, @"<meta[^>]+charset\s*=\s*[""']?\s*([\w-]+)", IC);
            if (m.Success)
            {
                string cs = m.Groups[1].Value.ToLowerInvariant();
                // as browsers read these two labels (.NET's own EUC-KR lacks the syllables added later, e.g. U+B42C; its ISO-8859-1 has no curly quotes, dashes or euro sign)
                if (cs == "euc-kr") cs = "ks_c_5601-1987"; else if (cs == "iso-8859-1") cs = "windows-1252";
                if (cs != "utf-8" && cs != "utf8")
                {
                    try { Encoding enc = Encoding.GetEncoding(cs); LinkedFallback = enc; return enc.GetString(b); } catch { }
                }
            }
            // no declaration and not UTF-8: an old page in the code page of its PC (a browser guesses the same way)
            try { return StrictUtf8.GetString(b); }
            catch (ArgumentException) { }
            try { LinkedFallback = Encoding.Default; return Encoding.Default.GetString(b); } catch { return Encoding.UTF8.GetString(b); }
        }

        static string DataUri(string url, string baseDir, PrepResult r, string what)
        {
            if (IsInert(url)) return null;
            if (Remote(url, r)) { NoteRemote(url, r); return null; }
            string p = LocalPath(url, baseDir);
            if (p == null || !File.Exists(p)) { string miss = url.Trim() + " (" + what + ")"; if (!r.Missing.Contains(miss)) r.Missing.Add(miss); return null; }
            string mime = Mime(p);
            if (mime == null)
            {
                // not a picture, sound, video or font this build knows: it stays outside the page, and the report says so
                if (!r.Unknown.Contains(p)) { r.Unknown.Add(p); r.Notes.Add("not put inside the page (a file type the build does not embed): " + url.Trim() + " (" + what + "). The slide show will not find it."); }
                return null;
            }
            if (mime == "image/webp") r.Issues.Add(new Issue { Severity = "error", Rule = "img-webp", Message = "WebP images do not display in IE11; convert the file to PNG or JPEG.", Snippet = url.Trim() });
            if (mime == "font/woff2") r.Issues.Add(new Issue { Severity = "warn", Rule = "font-woff2", Message = "WOFF2 fonts are ignored by IE11; add a WOFF source or rely on an installed font.", Snippet = url.Trim() });
            byte[] b = File.ReadAllBytes(p);
            b = Slim(b, ref mime, r, Path.GetFileName(p));
            r.InlinedBytes += b.Length;
            return "data:" + mime + ";base64," + Convert.ToBase64String(b);
        }

        // ------------------------------------------------------------------ files a page loads while it runs
        // A page in a browser asks its folder for more files while it runs: fetch("data/items.json"),
        // img.src = "img/a.png", new Audio(...), new Worker("worker.js"), "icons/" + name + ".png", and module
        // scripts import other module files. In a presentation there is no folder, so for the modern engine (and
        // the web version and PowerPoint for Mac, which show the same document) those files are put inside the
        // page too: the build reads the addresses out of the page's scripts, and assets\harness-files.txt hands
        // the files out when the page asks for them. Module files go into an import map.
        public static string FilesShim = "";
        public static int FolderMaxFiles = 300;
        public static long FolderMaxBytes = 24L * 1024 * 1024;

        // the text of assets\harness-files.txt, folded into one line
        public static void SetFilesShim(string text) { FilesShim = Folded(text); }

        // the text of assets\harness-modules.txt, folded into one line: it loads the module files itself where the
        // browser does not use the import map (the content block of PowerPoint for Mac)
        public static string ModulesShim = "";
        public static void SetModulesShim(string text) { ModulesShim = Folded(text); }

        // the entry of the import map that assets\harness-modules.txt asks for, to see whether the browser uses the map
        const string ModuleCheck = "\"ih-file/ok\":\"data:text/javascript,export default 1\"";
        // import() as the browser has it, for the loader: with one argument, and (in a script of its own, because a
        // browser that does not know the second argument refuses the whole script) with two
        const string ModuleStart = "<script>window.__ihDyn=function(u){return import(u)}</script><script>window.__ihDyn2=function(u,o){return import(u,o)}</script><script>";

        static string Folded(string text)
        {
            text = Regex.Replace((text ?? "").Trim(), @"/\*[\s\S]*?\*/", "");
            return Regex.Replace(text.Replace("\r", ""), @"\s*\n\s*", " ").Trim().Replace("</script", "<\\/script");
        }

        static string FileMime(string path)
        {
            string m = Mime(path);
            if (m != null) return m;
            switch (Path.GetExtension(path).ToLowerInvariant())
            {
                case ".json": return "application/json";
                case ".geojson": return "application/geo+json";
                case ".webmanifest": return "application/manifest+json";
                case ".csv": return "text/csv";
                case ".tsv": return "text/tab-separated-values";
                case ".txt": case ".text": case ".glsl": case ".frag": case ".vert": case ".wgsl": case ".yaml": case ".yml": case ".srt": return "text/plain";
                case ".md": case ".markdown": return "text/markdown";
                case ".xml": case ".gpx": case ".kml": return "application/xml";
                case ".html": case ".htm": return "text/html";
                case ".js": case ".mjs": return "text/javascript";
                case ".css": return "text/css";
                case ".wasm": return "application/wasm";
                case ".gltf": return "model/gltf+json";
                case ".glb": return "model/gltf-binary";
                case ".bin": case ".dat": return "application/octet-stream";
                case ".pdf": return "application/pdf";
                default: return null;
            }
        }

        static bool TextMime(string mime)
        {
            return mime.StartsWith("text/", StringComparison.Ordinal) || mime.EndsWith("json", StringComparison.Ordinal) || mime == "application/xml";
        }

        static string FileUri(string path, PrepResult r)
        {
            string mime = FileMime(path);
            if (mime == null) return null;
            byte[] b;
            if (TextMime(mime)) { b = new UTF8Encoding(false).GetBytes(ReadText(path)); mime += ";charset=utf-8"; }
            else
            {
                b = File.ReadAllBytes(path);
                if (mime.StartsWith("image/", StringComparison.Ordinal)) b = Slim(b, ref mime, r, Path.GetFileName(path));
            }
            r.InlinedBytes += b.Length;
            return "data:" + mime + ";base64," + Convert.ToBase64String(b);
        }

        // The name of a file in the table: the address without ?query and #part, "./" and "a/../" taken out.
        // assets\harness-files.txt brings what the page asks for into the same form (clean).
        static string FileKey(string addr)
        {
            string u = addr.Trim();
            int q = u.IndexOfAny(new[] { '?', '#' });
            if (q >= 0) u = u.Substring(0, q);
            try { u = Uri.UnescapeDataString(u); } catch { }
            var parts = new List<string>();
            foreach (string part in u.Replace('\\', '/').Split('/'))
            {
                if (part == "..") { if (parts.Count > 0 && parts[parts.Count - 1] != "..") parts.RemoveAt(parts.Count - 1); else parts.Add(".."); }
                else if (part != "." && part != "") parts.Add(part);
            }
            return string.Join("/", parts.ToArray());
        }

        // (from 0 characters on: with "" or "x" left out, the quote that closes one text was taken for the
        // one that opens the next, and the files named later on that line were not found)
        static readonly Regex StrRx = new Regex(@"""([^""\\\n]{0,260})""|'([^'\\\n]{0,260})'|`([^`\\\n]{0,260})`");
        static readonly Regex DataAttrRx = new Regex(@"\sdata-[\w-]+\s*=\s*(?:""([^""]{2,260})""|'([^']{2,260})')", IC);
        static readonly char[] NotAddr = { '<', '>', '"', '\'', '|', '*', ':', ';', '{', '}', '\t', '=', ',', '(', ')' };

        // script: the text of a script of the page. Every text in quotes that names a file of the page's folder
        // (or the start of such names: a folder, a folder plus the first letters) brings that file in.
        static void RuntimeFiles(string script, string baseDir, PrepResult r)
        {
            if (string.IsNullOrEmpty(baseDir)) return;
            foreach (Match m in StrRx.Matches(script))
            {
                string v = m.Groups[1].Success ? m.Groups[1].Value : (m.Groups[2].Success ? m.Groups[2].Value : m.Groups[3].Value);
                if (m.Groups[3].Success)
                {
                    int d = v.IndexOf("${", StringComparison.Ordinal);    // `img/${name}.png`: what stands before the first value
                    if (d == 0) continue;
                    if (d > 0) { v = v.Substring(0, d); if (v.IndexOf('/') < 0) continue; RuntimeFile(v, baseDir, r, true); continue; }
                }
                RuntimeFile(v, baseDir, r, false);
            }
        }

        static void RuntimeAttrs(string markup, string baseDir, PrepResult r)
        {
            if (string.IsNullOrEmpty(baseDir) || markup.IndexOf("data-", StringComparison.OrdinalIgnoreCase) < 0) return;
            foreach (Match m in DataAttrRx.Matches(markup))
            {
                string v = AttrDecode(m.Groups[1].Success ? m.Groups[1].Value : m.Groups[2].Value);
                if (v.Length <= 260) RuntimeFile(v, baseDir, r, false);
            }
        }

        static void RuntimeFile(string v, string baseDir, PrepResult r, bool startOnly)
        {
            if (r.BaseUrl != null) return;
            string bare = v.Trim(); int q = bare.IndexOfAny(new[] { '?', '#' }); if (q >= 0) bare = bare.Substring(0, q);
            bare = bare.Replace('\\', '/');
            if (bare.Length < 2 || bare.IndexOfAny(NotAddr) >= 0 || bare.StartsWith("//", StringComparison.Ordinal)) return;
            if (bare.IndexOf('.') < 0 && bare.IndexOf('/') < 0) return;
            if (r.Tried.ContainsKey(bare)) return;
            r.Tried[bare] = "";
            try
            {
                if (!startOnly && Regex.IsMatch(bare, @"[^/]\.[A-Za-z0-9]{1,10}$") && FileMime(bare) != null)
                {
                    string p = LocalPath(bare, baseDir);
                    if (p != null && File.Exists(p)) { PutFile(FileKey(bare), p, r); return; }
                }
                // the start of an address: "icons/" + name + ".png", "img/slide-" + n + ".jpg"
                int sl = bare.LastIndexOf('/');
                if (sl < 1) return;
                string folder = bare.Substring(0, sl + 1), first = bare.Substring(sl + 1);
                if (FileKey(folder).Length == 0 || FileKey(folder).EndsWith("..", StringComparison.Ordinal)) return;
                string fp = LocalPath(folder + "x", baseDir);
                if (fp == null) return;
                string dir = Path.GetDirectoryName(fp);
                string home = Path.GetFullPath(baseDir).TrimEnd('\\') + "\\";
                // only a folder below the folder of the page ("./" and "../" would be everything around it)
                if (!(dir.TrimEnd('\\') + "\\").StartsWith(home, StringComparison.OrdinalIgnoreCase) || (dir.TrimEnd('\\') + "\\").Length <= home.Length || !Directory.Exists(dir)) return;
                string[] all = Directory.GetFiles(dir);
                Array.Sort(all, StringComparer.OrdinalIgnoreCase);
                int taken = 0, left = 0;
                foreach (string f in all)
                {
                    string name = Path.GetFileName(f);
                    if (first.Length > 0 && !name.StartsWith(first, StringComparison.OrdinalIgnoreCase)) continue;
                    if (FileMime(f) == null) continue;
                    string key = FileKey(folder + name);
                    if (r.FileKeys.Contains(key)) continue;
                    long size = new FileInfo(f).Length;
                    if (r.FolderFiles >= FolderMaxFiles || r.FolderBytes + size > FolderMaxBytes) { left++; continue; }
                    r.FolderFiles++; r.FolderBytes += size; taken++;
                    PutFile(key, f, r);
                }
                if (left > 0) r.Notes.Add("a script of the page builds addresses that start with \"" + bare + "\": " + left + " file(s) of that folder were NOT put inside the page (at most " + FolderMaxFiles + " files and " + Kb(FolderMaxBytes) + " come in this way). Write the addresses of the files the page uses in full (a list of names in the script is enough).");
            }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
            catch (ArgumentException) { }
            catch (NotSupportedException) { }
        }

        static void PutFile(string key, string path, PrepResult r)
        {
            if (key.Length == 0 || r.FileKeys.Contains(key)) return;
            string uri = FileUri(path, r);
            if (uri == null) return;
            r.FileKeys.Add(key);
            r.Files.Add(new[] { key, uri });
        }

        // Module scripts: import ... from "./util.js", export ... from, import("./page.js"). The file is given a
        // name of its own ("ih-file/0/util.js") that an import map of the page leads to the file's text, and the
        // files it imports in turn are handled the same way (so two files may import each other, and a file that
        // several import exists once).
        static readonly Regex ImpFromRx = new Regex(@"(?<![\w$.])((?:import|export)\s*[\w$*{},\s]*?\bfrom\s*)([""'])([^""'\n]+)\2");
        static readonly Regex ImpBareRx = new Regex(@"(?<![\w$.])(import\s*)([""'])([^""'\n]+)\2");
        static readonly Regex ImpDynRx = new Regex(@"(?<![\w$.])(import\s*\(\s*)([""'`])([^""'`\n$]+)\2(?=\s*[,)])");

        static string ModuleLinks(string code, string dir, PrepResult r)
        {
            if (string.IsNullOrEmpty(dir) || code.IndexOf("import", StringComparison.Ordinal) < 0 && code.IndexOf("export", StringComparison.Ordinal) < 0) return code;
            MatchEvaluator ev = delegate(Match m)
            {
                string name = ModuleName(m.Groups[3].Value, dir, r);
                return name == null ? m.Value : m.Groups[1].Value + "\"" + name + "\"";
            };
            // import("./page.js") -> __ihImport("ih-file/1/page.js"): the browser's own import() where the import
            // map is used, the loader of assets\harness-modules.txt where it is not
            MatchEvaluator late = delegate(Match m)
            {
                string name = ModuleName(m.Groups[3].Value, dir, r);
                return name == null ? m.Value : "__ihImport(\"" + name + "\"";
            };
            return ImpDynRx.Replace(ImpBareRx.Replace(ImpFromRx.Replace(code, ev), ev), late);
        }

        static string ModuleName(string spec, string dir, PrepResult r)
        {
            string s = spec.Trim();
            if (r.BaseUrl != null || s.StartsWith("//", StringComparison.Ordinal)) return null;
            if (!(s.StartsWith("./", StringComparison.Ordinal) || s.StartsWith("../", StringComparison.Ordinal) || s.StartsWith("/", StringComparison.Ordinal))) return null;
            string p;
            try { p = LocalPath(s, dir); if (p == null || !File.Exists(p)) return null; } catch { return null; }
            string name;
            if (r.ModuleNames.TryGetValue(p, out name)) return name;
            string mime = FileMime(p);
            if (mime == null) return null;
            name = "ih-file/" + r.ModuleNames.Count + "/" + Regex.Replace(Path.GetFileName(p), @"[^A-Za-z0-9.\-_]", "_");
            r.ModuleNames[p] = name;
            string uri;
            if (mime == "text/javascript")
            {
                string code = ReadText(p);
                NotePulled(r, p, "js", code);
                code = ModuleLinks(code, Path.GetDirectoryName(p), r);
                r.InlinedBytes += code.Length;
                uri = "data:text/javascript;charset=utf-8;base64," + Convert.ToBase64String(new UTF8Encoding(false).GetBytes(code));
            }
            else uri = FileUri(p, r);
            r.Modules.Add(new[] { name, uri });
            return name;
        }

        static string ModuleUri(string name, PrepResult r)
        {
            foreach (string[] m in r.Modules) if (m[0] == name) return m[1];
            return null;
        }

        static bool IsImportMap(string open) { return (Attr(open, "type") ?? "").Trim().ToLowerInvariant() == "importmap"; }

        // ------------------------------------------------------------------ pictures
        // A picture straight from a camera or a design tool is often several times larger than a slide can show.
        // Large files are scaled down to what a 4K screen can use, photographs stored as PNG or BMP become JPEG,
        // and a JPEG that carries a rotation note is turned upright (the slide show engine ignores the note).
        public static int ImageMaxSide = 3840;          // longest side kept, in px; 0 = leave every picture as it is
        public static int ImageMinBytes = 300 * 1024;   // smaller files are left alone (unless they need turning)

        static string Kb(long n) { return n >= 1024 * 1024 ? (n / 1048576.0).ToString("0.0", System.Globalization.CultureInfo.InvariantCulture) + " MB" : (n / 1024) + " KB"; }

        static bool Opaque(System.Drawing.Bitmap bmp)
        {
            var d = bmp.LockBits(new System.Drawing.Rectangle(0, 0, bmp.Width, bmp.Height), System.Drawing.Imaging.ImageLockMode.ReadOnly, System.Drawing.Imaging.PixelFormat.Format32bppArgb);
            try
            {
                int n = Math.Abs(d.Stride) * d.Height;
                byte[] px = new byte[n];
                System.Runtime.InteropServices.Marshal.Copy(d.Scan0, px, 0, n);
                for (int i = 3; i < n; i += 4) if (px[i] < 250) return false;
                return true;
            }
            finally { bmp.UnlockBits(d); }
        }

        static byte[] Encode(System.Drawing.Bitmap bmp, bool jpeg, long quality)
        {
            using (var ms = new MemoryStream())
            {
                if (!jpeg) { bmp.Save(ms, System.Drawing.Imaging.ImageFormat.Png); return ms.ToArray(); }
                System.Drawing.Imaging.ImageCodecInfo codec = null;
                foreach (var c in System.Drawing.Imaging.ImageCodecInfo.GetImageEncoders()) if (c.FormatID == System.Drawing.Imaging.ImageFormat.Jpeg.Guid) codec = c;
                using (var ep = new System.Drawing.Imaging.EncoderParameters(1))
                {
                    ep.Param[0] = new System.Drawing.Imaging.EncoderParameter(System.Drawing.Imaging.Encoder.Quality, quality);
                    using (var flat = new System.Drawing.Bitmap(bmp.Width, bmp.Height, System.Drawing.Imaging.PixelFormat.Format24bppRgb))
                    {
                        using (var g = System.Drawing.Graphics.FromImage(flat)) { g.Clear(System.Drawing.Color.White); g.DrawImageUnscaled(bmp, 0, 0); }
                        flat.Save(ms, codec, ep);
                    }
                }
                return ms.ToArray();
            }
        }

        static byte[] Slim(byte[] b, ref string mime, PrepResult r, string name)
        {
            if (ImageMaxSide <= 0) return b;
            if (mime != "image/png" && mime != "image/jpeg" && mime != "image/bmp") return b;
            try
            {
                using (var ms = new MemoryStream(b))
                using (var img = System.Drawing.Image.FromStream(ms))
                {
                    int w = img.Width, h = img.Height, turn = 1;
                    if (mime == "image/jpeg") { try { if (Array.IndexOf(img.PropertyIdList, 0x0112) >= 0) turn = BitConverter.ToUInt16(img.GetPropertyItem(0x0112).Value, 0); } catch { } }
                    bool rotate = turn > 1 && turn <= 8, big = b.Length >= ImageMinBytes;
                    double k = Math.Min(1.0, (double)ImageMaxSide / Math.Max(w, h));
                    if (!rotate && !big) return b;
                    if (!rotate && k >= 1.0 && mime == "image/jpeg") return b;       // a JPEG of a sensible size is not encoded again
                    int nw = Math.Max(1, (int)Math.Round(w * k)), nh = Math.Max(1, (int)Math.Round(h * k));
                    using (var bmp = new System.Drawing.Bitmap(nw, nh, System.Drawing.Imaging.PixelFormat.Format32bppArgb))
                    {
                        using (var g = System.Drawing.Graphics.FromImage(bmp))
                        using (var ia = new System.Drawing.Imaging.ImageAttributes())
                        {
                            g.InterpolationMode = System.Drawing.Drawing2D.InterpolationMode.HighQualityBicubic;
                            g.PixelOffsetMode = System.Drawing.Drawing2D.PixelOffsetMode.HighQuality;
                            g.CompositingMode = System.Drawing.Drawing2D.CompositingMode.SourceCopy;
                            ia.SetWrapMode(System.Drawing.Drawing2D.WrapMode.TileFlipXY);
                            g.DrawImage(img, new System.Drawing.Rectangle(0, 0, nw, nh), 0, 0, w, h, System.Drawing.GraphicsUnit.Pixel, ia);
                        }
                        if (rotate)
                        {
                            System.Drawing.RotateFlipType[] map = { System.Drawing.RotateFlipType.RotateNoneFlipNone, System.Drawing.RotateFlipType.RotateNoneFlipNone, System.Drawing.RotateFlipType.RotateNoneFlipX, System.Drawing.RotateFlipType.Rotate180FlipNone, System.Drawing.RotateFlipType.Rotate180FlipX, System.Drawing.RotateFlipType.Rotate90FlipX, System.Drawing.RotateFlipType.Rotate90FlipNone, System.Drawing.RotateFlipType.Rotate270FlipX, System.Drawing.RotateFlipType.Rotate270FlipNone };
                            bmp.RotateFlip(map[turn]);
                        }
                        // a photograph: JPEG already, or an opaque picture that PNG could not make small (more than a byte per pixel)
                        bool jpeg = mime == "image/jpeg";
                        byte[] o = null;
                        if (!jpeg && Opaque(bmp))
                        {
                            if (mime == "image/bmp") { o = Encode(bmp, false, 0); jpeg = (double)o.Length / ((double)bmp.Width * bmp.Height) > 1.0; if (jpeg) o = null; }
                            else jpeg = (double)b.Length / ((double)w * h) > 1.0;
                        }
                        if (o == null) o = Encode(bmp, jpeg, 86L);
                        if (!rotate && o.Length > b.Length * 0.85) return b;                // not worth it
                        string was = mime;
                        mime = jpeg ? "image/jpeg" : "image/png";
                        r.Notes.Add("picture " + name + ": " + w + " x " + h + " px, " + Kb(b.Length) + " -> " + bmp.Width + " x " + bmp.Height + " px " + (jpeg ? "JPEG" : "PNG") + ", " + Kb(o.Length) + (rotate ? " (turned upright)" : "") + (was != mime ? " (was " + was.Substring(6).ToUpperInvariant() + ")" : ""));
                        return o;
                    }
                }
            }
            catch { return b; }                                                            // a picture the system cannot decode goes in as it is
        }

        static readonly Regex CssUrlRx = new Regex(@"url\(\s*(?:""([^""]*)""|'([^']*)'|([^)""']*))\s*\)", IC);

        static string CssUrls(string css, string baseDir, PrepResult r)
        {
            return CssUrlRx.Replace(css, delegate(Match m)
            {
                string u = m.Groups[1].Success ? m.Groups[1].Value : (m.Groups[2].Success ? m.Groups[2].Value : m.Groups[3].Value);
                string d = DataUri(u, baseDir, r, "css url");
                return d == null ? m.Value : "url(\"" + d + "\")";
            });
        }

        static string CssImports(string css, string baseDir, PrepResult r, int depth)
        {
            return Regex.Replace(css, @"@import\s+(?:url\(\s*)?[""']?([^""')\s;]+)[""']?\s*\)?[^;]*;", delegate(Match m)
            {
                string u = m.Groups[1].Value;
                if (Remote(u, r)) { NoteRemote(u, r); return m.Value; }
                string p = LocalPath(u, baseDir);
                if (p == null || !File.Exists(p) || depth > 4) { r.Missing.Add(u + " (@import)"); return m.Value; }
                string sub = ReadText(p);
                string dir = Path.GetDirectoryName(p);
                r.Notes.Add("inlined style sheet " + Path.GetFileName(p));
                return CssUrls(CssImports(sub, dir, r, depth + 1), dir, r);
            }, IC);
        }

        static string MarkupResources(string markup, string baseDir, PrepResult r)
        {
            // style sheets
            markup = Regex.Replace(markup, @"<link\b[^>]*>", delegate(Match m)
            {
                string tag = m.Value;
                string rel = (Attr(tag, "rel") ?? "").ToLowerInvariant();
                string href = Attr(tag, "href");
                string onload = AttrDecode(Attr(tag, "onload") ?? "");
                bool sheet = rel.Contains("stylesheet");
                // a style sheet that is switched on when it has loaded:
                //   <link rel="preload" as="style" href="a.css" onload="this.rel='stylesheet'">
                if (!sheet && rel.Contains("preload") && (Attr(tag, "as") ?? "").Trim().ToLowerInvariant() == "style" && Regex.IsMatch(onload, @"\brel\s*=\s*[""']stylesheet", IC)) sheet = true;
                if (!sheet)
                {
                    if (rel.Contains("icon") || rel == "manifest" || rel == "preload" || rel == "modulepreload" || rel == "prefetch" || rel == "preconnect" || rel == "dns-prefetch") return "";
                    return tag;
                }
                if (href == null) return tag;
                if (Remote(href, r)) { NoteRemote(href, r); return tag; }
                string p = LocalPath(href, baseDir);
                if (p == null || !File.Exists(p)) { r.Missing.Add(href + " (style sheet)"); return tag; }
                string css = ReadText(p, Attr(tag, "charset"));
                string dir = Path.GetDirectoryName(p);
                NotePulled(r, p, "css", css);
                css = CssUrls(CssImports(css, dir, r, 0), dir, r);
                r.InlinedBytes += css.Length;
                // a sheet that is off until a script of the page switches it on (another theme): it stays a <link>,
                // with the sheet inside its address
                if (rel.Contains("alternate") || HasFlag(tag, "disabled"))
                {
                    r.Notes.Add("put the style sheet " + Path.GetFileName(p) + " inside its <link> (it is off until the page switches it on)");
                    string d = "data:text/css;charset=utf-8;base64," + Convert.ToBase64String(Encoding.UTF8.GetBytes(css));
                    return Regex.Replace(tag, @"(\shref\s*=\s*)(?:""[^""]*""|'[^']*'|[^\s>]+)", delegate(Match a) { return a.Groups[1].Value + "\"" + d + "\""; }, IC);
                }
                r.Notes.Add("inlined style sheet " + Path.GetFileName(p));
                string media = Attr(tag, "media");
                // <link rel="stylesheet" media="print" onload="this.media='all'">: the media it gets once it has loaded
                Match mm = Regex.Match(onload, @"\bmedia\s*=\s*[""']([^""']*)[""']", IC);
                if (mm.Success) media = mm.Groups[1].Value;
                if (media != null && media.Trim().ToLowerInvariant() == "all") media = null;
                return "<style" + (string.IsNullOrEmpty(media) ? "" : " media=\"" + media + "\"") + ">\n" + css.Replace("</style", "<\\/style") + "\n</style>";
            }, IC);
            // the page says where a browser would look for its files: <base href="assets/">. It is followed here
            // (Begin reads it), and taken out: inside the presentation the page has no folder.
            markup = Regex.Replace(markup, @"<base\b[^>]*>", "", IC);
            // an SVG file that <use> elements point into (a sprite sheet): browsers do not follow such an address
            // into a data URI, so the file goes into the page once and the address becomes "#id"
            markup = Regex.Replace(markup, @"<use\b[^>]*>", delegate(Match m)
            {
                string tag = m.Value;
                foreach (string an in new[] { "href", "xlink:href" })
                {
                    string v = Attr(tag, an);
                    if (v == null || v.TrimStart().StartsWith("#") || IsInert(v)) continue;
                    int hash = v.IndexOf('#');
                    if (hash < 0) continue;
                    if (Remote(v, r)) { NoteRemote(v, r); continue; }
                    string p = LocalPath(v, baseDir);
                    if (p == null || !File.Exists(p)) { string miss = v.Trim() + " (<use " + an + ">)"; if (!r.Missing.Contains(miss)) r.Missing.Add(miss); continue; }
                    if (!r.Sprites.Contains(p))
                    {
                        string svg = ReadText(p);
                        svg = Regex.Replace(svg, @"<\?xml[\s\S]*?\?>|<!DOCTYPE[^>]*>|<!--[\s\S]*?-->", "", IC).Trim();
                        r.Sprites.Add(p);
                        r.SpriteMarkup.Add(MarkupResources(svg, Path.GetDirectoryName(p), r));
                        r.InlinedBytes += svg.Length;
                        r.Notes.Add("put the SVG file " + Path.GetFileName(p) + " inside the page (its <use> elements point into it)");
                    }
                    string frag = v.Substring(hash);
                    tag = Regex.Replace(tag, @"(\s" + Regex.Escape(an) + @"\s*=\s*)(?:""[^""]*""|'[^']*'|[^\s>]+)", delegate(Match a) { return a.Groups[1].Value + "\"" + frag + "\""; }, IC);
                }
                return tag;
            }, IC);
            // a page of this PC shown in a frame: the frame gets the whole page, prepared the same way
            markup = Regex.Replace(markup, @"<iframe\b[^>]*>", delegate(Match m)
            {
                string tag = m.Value;
                string v = Attr(tag, "src");
                if (v == null || IsInert(v) || Attr(tag, "srcdoc") != null || r.Depth > 0) return tag;
                if (Remote(v, r)) { NoteRemote(v, r); return tag; }
                string p = LocalPath(v, baseDir);
                if (p == null || !File.Exists(p)) { string miss = v.Trim() + " (<iframe src>)"; if (!r.Missing.Contains(miss)) r.Missing.Add(miss); return tag; }
                string ext = Path.GetExtension(p).ToLowerInvariant();
                if (ext != ".html" && ext != ".htm" && ext != ".xhtml") { string d0 = DataUri(v, baseDir, r, "<iframe src>"); if (d0 == null) return tag; return Regex.Replace(tag, @"(\ssrc\s*=\s*)(?:""[^""]*""|'[^']*'|[^\s>]+)", delegate(Match a) { return a.Groups[1].Value + "\"" + d0 + "\""; }, IC); }
                Encoding keep = LinkedFallback;
                PrepState inner;
                try { inner = Begin(ReadPage(p), Path.GetDirectoryName(p), false, 1); }
                finally { LinkedFallback = keep; }
                foreach (string x in inner.R.Missing) if (!r.Missing.Contains(x)) r.Missing.Add(x);
                foreach (string x in inner.R.External) if (!r.External.Contains(x)) r.External.Add(x);
                r.InlinedBytes += inner.Doc.Length;
                r.Notes.Add("put the page " + Path.GetFileName(p) + " inside its <iframe> (PowerPoint for Mac cannot show a slide whose page has a frame)");
                tag = DropAttr(tag, "src");
                return tag.Substring(0, tag.Length - 1).TrimEnd('/') + " srcdoc=\"" + AttrEncode("<!DOCTYPE html>\n" + inner.Doc).Replace("<", "&lt;") + "\">";
            }, IC);
            // src / poster / href of media elements
            markup = Regex.Replace(markup, @"<(img|source|video|audio|input|image|embed|track|object)\b[^>]*>", delegate(Match m)
            {
                string tag = m.Value;
                string name = m.Groups[1].Value.ToLowerInvariant();
                // <img srcset="a.png 1x, b.png 2x"> without src: the largest of its pictures becomes the src (srcset goes below)
                if (name == "img" && Attr(tag, "src") == null)
                {
                    string set = AttrDecode(Attr(tag, "srcset") ?? "");
                    if (set.Length > 0 && set.IndexOf("data:", StringComparison.OrdinalIgnoreCase) < 0)
                    {
                        string best = null; double bestN = -1;
                        foreach (string part in set.Split(','))
                        {
                            string[] f = part.Trim().Split(new[] { ' ', '\t', '\n' }, StringSplitOptions.RemoveEmptyEntries);
                            if (f.Length == 0) continue;
                            double n = 1; if (f.Length > 1) double.TryParse(f[1].TrimEnd('x', 'w', 'X', 'W'), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out n);
                            if (n > bestN) { bestN = n; best = f[0]; }
                        }
                        if (best != null) tag = tag.Substring(0, tag.Length - 1).TrimEnd('/') + " src=\"" + AttrEncode(best) + "\">";
                    }
                }
                foreach (string an in (name == "object" ? new[] { "data" } : new[] { "src", "poster", "xlink:href", "href" }))
                {
                    string v = Attr(tag, an);
                    if (v == null) continue;
                    string d = DataUri(v, baseDir, r, "<" + m.Groups[1].Value.ToLowerInvariant() + " " + an + ">");
                    if (d == null) continue;
                    tag = Regex.Replace(tag, @"(\s" + Regex.Escape(an) + @"\s*=\s*)(?:""[^""]*""|'[^']*'|[^\s>]+)", delegate(Match a) { return a.Groups[1].Value + "\"" + d + "\""; }, IC);
                }
                if (Attr(tag, "srcset") != null) tag = Regex.Replace(tag, @"\ssrcset\s*=\s*(?:""[^""]*""|'[^']*')", "", IC);
                return tag;
            }, IC);
            // style attributes
            markup = Regex.Replace(markup, @"(\sstyle\s*=\s*)(""[^""]*""|'[^']*')", delegate(Match m)
            {
                string v = m.Groups[2].Value;
                if (v.IndexOf("url(", StringComparison.OrdinalIgnoreCase) < 0) return m.Value;
                char q = v[0];
                string inner = CssUrlRx.Replace(v.Substring(1, v.Length - 2), delegate(Match u)
                {
                    string uu = u.Groups[1].Success ? u.Groups[1].Value : (u.Groups[2].Success ? u.Groups[2].Value : u.Groups[3].Value);
                    string d = DataUri(uu, baseDir, r, "style attribute");
                    return d == null ? u.Value : "url(" + d + ")";
                });
                return m.Groups[1].Value + q + inner + q;
            }, IC);
            return markup;
        }

        // ------------------------------------------------------------------ CSS custom properties

        class VarDecl { public string Name, Value, Selector; public int Depth, Start, End; public Seg Owner; }

        static string BlankCssComments(string css)
        {
            return Regex.Replace(css, @"/\*[\s\S]*?\*/", delegate(Match m) { return Regex.Replace(m.Value, @"[^\n]", " "); });
        }

        static void FindVarDecls(Seg seg, List<VarDecl> outList)
        {
            string css = BlankCssComments(seg.Text);
            var stack = new List<string>();
            int segStart = 0; char quote = '\0'; int paren = 0;
            for (int i = 0; i < css.Length; i++)
            {
                char c = css[i];
                if (quote != '\0') { if (c == '\\') i++; else if (c == quote) quote = '\0'; continue; }
                if (c == '"' || c == '\'') { quote = c; continue; }
                if (c == '(') { paren++; continue; }
                if (c == ')') { if (paren > 0) paren--; continue; }
                if (paren > 0) continue;
                if (c == '{') { stack.Add(css.Substring(segStart, i - segStart).Trim()); segStart = i + 1; }
                else if (c == ';' || c == '}')
                {
                    if (stack.Count > 0)
                    {
                        string decl = css.Substring(segStart, i - segStart);
                        Match m = Regex.Match(decl, @"^\s*(--[\w-]+)\s*:([\s\S]*)$");
                        if (m.Success) outList.Add(new VarDecl { Name = m.Groups[1].Value, Value = m.Groups[2].Value.Trim(), Selector = stack[stack.Count - 1], Depth = stack.Count, Start = segStart, End = (c == ';' ? i + 1 : i), Owner = seg });
                    }
                    if (c == '}' && stack.Count > 0) stack.RemoveAt(stack.Count - 1);
                    segStart = i + 1;
                }
            }
        }

        static bool RootSelector(string sel)
        {
            foreach (string part in sel.Split(','))
            {
                string p = part.Trim().ToLowerInvariant();
                if (p != ":root" && p != "html" && p != "body") return false;
            }
            return sel.Trim().Length > 0;
        }

        static readonly Regex VarRx = new Regex(@"var\(\s*(--[\w-]+)\s*", IC);

        // Replaces var(--name[, fallback]) using the map; unknown names keep their fallback, or stay as they are.
        static string ReplaceVars(string text, Dictionary<string, string> map, int depth)
        {
            if (depth > 12) return text;
            var sb = new StringBuilder();
            int pos = 0;
            while (true)
            {
                Match m = VarRx.Match(text, pos);
                if (!m.Success) { sb.Append(text, pos, text.Length - pos); break; }
                int start = m.Index;
                int i = start + m.Length;
                int level = 1; int argStart = -1;
                if (i < text.Length && text[i] == ',') { argStart = i + 1; }
                int j = i;
                for (; j < text.Length; j++)
                {
                    if (text[j] == '(') level++;
                    else if (text[j] == ')') { level--; if (level == 0) break; }
                }
                if (j >= text.Length) { sb.Append(text, pos, text.Length - pos); break; }
                string name = m.Groups[1].Value;
                string fallback = argStart >= 0 ? text.Substring(argStart, j - argStart).Trim() : null;
                sb.Append(text, pos, start - pos);
                if (map.ContainsKey(name)) sb.Append(ReplaceVars(map[name], map, depth + 1));
                else if (fallback != null) sb.Append(ReplaceVars(fallback, map, depth + 1));
                else sb.Append(text, start, j + 1 - start);
                pos = j + 1;
            }
            return sb.ToString();
        }

        static void InlineCssVars(List<Seg> segs, PrepResult r)
        {
            var decls = new List<VarDecl>();
            bool anyUse = false, jsTouches = false;
            foreach (var s in segs)
            {
                if (s.Kind == 3) { FindVarDecls(s, decls); if (Regex.IsMatch(s.Text, @"var\(\s*--", IC)) anyUse = true; }
                else if (s.Kind == 0) { if (Regex.IsMatch(s.Text, @"var\(\s*--", IC)) anyUse = true; }
                else if (s.Kind == 2) { if (Regex.IsMatch(s.Text, @"(setProperty|getPropertyValue)\(\s*[""']--")) jsTouches = true; }
            }
            if (decls.Count == 0 && !anyUse) return;
            if (jsTouches) { r.Notes.Add("CSS variables are read or set by script: not resolved automatically"); return; }
            var count = new Dictionary<string, int>();
            foreach (var d in decls) { int n; count.TryGetValue(d.Name, out n); count[d.Name] = n + 1; }
            var map = new Dictionary<string, string>();
            var good = new List<VarDecl>();
            var kept = new List<string>();
            foreach (var d in decls)
            {
                if (count[d.Name] == 1 && d.Depth == 1 && RootSelector(d.Selector)) { map[d.Name] = d.Value; good.Add(d); }
                else if (!kept.Contains(d.Name)) kept.Add(d.Name);
            }
            // remove the resolved declarations (back to front inside each style block)
            good.Sort(delegate(VarDecl a, VarDecl b) { return b.Start.CompareTo(a.Start); });
            foreach (var d in good) d.Owner.Text = d.Owner.Text.Remove(d.Start, d.End - d.Start);
            foreach (var s in segs)
            {
                if (s.Kind == 3) s.Text = ReplaceVars(s.Text, map, 0);
                else if (s.Kind == 0 && s.Text.IndexOf("var(", StringComparison.OrdinalIgnoreCase) >= 0)
                    s.Text = Regex.Replace(s.Text, @"(\sstyle\s*=\s*)(""[^""]*""|'[^']*')", delegate(Match m) { return m.Groups[1].Value + ReplaceVars(m.Groups[2].Value, map, 0); }, IC);
            }
            if (good.Count > 0) r.Notes.Add("CSS variables written out as plain values: " + good.Count + (kept.Count > 0 ? " (the others could not be, see next note)" : ""));
            if (kept.Count > 0) r.Notes.Add("CSS variables NOT written out, because they are defined more than once (e.g. a theme override) or outside :root/html/body. Replace them by hand: " + string.Join(", ", kept.ToArray()));
        }

        // ------------------------------------------------------------------ prepare

        // html: page source. baseDir: folder for relative references. harnessHead / harnessTail: one-line blocks
        // that go right after <head> and right before </body>. polyfills: script text added when the page uses
        // functions IE11 lacks ("" = never add).
        public static PrepResult Prepare(string html, string baseDir, string harnessHead, string harnessTail, string polyfills)
        {
            return Finish(Begin(html, baseDir), harnessHead, harnessTail, polyfills, "", "");
        }

        static readonly Regex StyleAttrRx = new Regex(@"(\sstyle\s*=\s*)(""[^""]*""|'[^']*')", IC);

        static bool IsJsType(string open)
        {
            string type = (Attr(open, "type") ?? "").Trim().ToLowerInvariant();
            return type == "" || type.Contains("javascript") || type.Contains("ecmascript") || type == "module";
        }

        static string AttrDecode(string s)
        {
            if (s.IndexOf('&') < 0) return s;
            return s.Replace("&quot;", "\"").Replace("&#34;", "\"").Replace("&#39;", "'").Replace("&apos;", "'").Replace("&lt;", "<").Replace("&gt;", ">").Replace("&amp;", "&");
        }

        static string AttrEncode(string s) { return s.Replace("&", "&amp;").Replace("\"", "&quot;"); }

        // Step 1: pulls the local files into the page and lists what a converter may want to rewrite.
        public static PrepState Begin(string html, string baseDir) { return Begin(html, baseDir, false, 0); }

        // modern: the page is for the modern engine (and the web version and PowerPoint for Mac, which get the same document)
        public static PrepState Begin(string html, string baseDir, bool modern) { return Begin(html, baseDir, modern, 0); }

        static PrepState Begin(string html, string baseDir, bool modern, int depth)
        {
            var st = new PrepState();
            var r = st.R;
            r.Depth = depth;
            st.Modern = modern;
            html = html.Replace("\r\n", "\n").Replace('\r', '\n');
            html = Regex.Replace(html, @"[\x00-\x08\x0B\x0C\x0E-\x1F]", "");
            html = StripHarness(html);
            st.Source = html;
            st.BaseDir = baseDir ?? "";
            var segs = Split(html);
            // <base href>: where the page says its files are. A folder of this PC is followed; a web site makes
            // every relative address an address of that site (the slide show needs the internet for those).
            foreach (var s in segs)
            {
                if (s.Kind != 0) continue;
                Match bm = Regex.Match(s.Text, @"<base\b[^>]*>", IC);
                if (!bm.Success) continue;
                string bh = Attr(bm.Value, "href");
                if (!string.IsNullOrEmpty(bh) && !IsInert(bh))
                {
                    if (IsExternal(bh)) { r.BaseUrl = bh.Trim(); r.Notes.Add("the page has <base href=\"" + bh.Trim() + "\">: its relative addresses are addresses of that web site"); }
                    else
                    {
                        string bp = LocalPath(bh.Trim().EndsWith("/") || bh.Trim().EndsWith("\\") ? bh.Trim() + "x" : bh, baseDir ?? "");
                        if (bp != null) { baseDir = Path.GetDirectoryName(bp); r.Notes.Add("the page has <base href=\"" + bh.Trim() + "\">: its files were taken from there"); }
                    }
                }
                break;
            }
            var outSegs = new List<Seg>();
            var deferred = new List<Seg>();
            foreach (var s in segs)
            {
                if (s.Kind == 1)
                {
                    if (Regex.IsMatch(s.Text, @"^<!--\s*saved from url=", IC)) continue;
                    outSegs.Add(s);
                }
                else if (s.Kind == 2)
                {
                    string src = Attr(s.Open, "src");
                    if (src != null && IsInert(src)) src = null;
                    bool isModule = (Attr(s.Open, "type") ?? "").Trim().ToLowerInvariant() == "module";
                    // <script defer src>: runs when the page has been read, in the order of the page. A script that is
                    // written into the page runs where it stands, so these are moved to the end of the body (below).
                    bool defer = src != null && !isModule && IsJsType(s.Open) && HasFlag(s.Open, "defer");
                    if (src != null && !Remote(src, r))
                    {
                        string p = LocalPath(src, baseDir);
                        if (p != null && File.Exists(p))
                        {
                            string code = ReadText(p, Attr(s.Open, "charset"));
                            NotePulled(r, p, "js", code);
                            if (modern) code = ModuleLinks(code, Path.GetDirectoryName(p), r);
                            r.InlinedBytes += code.Length;
                            s.Text = "\n" + Regex.Replace(code, @"</script", "<\\/script", IC) + "\n";
                            s.Open = DropAttr(DropAttr(DropAttr(DropAttr(s.Open, "src"), "charset"), "integrity"), "crossorigin");
                            r.Notes.Add("inlined script " + Path.GetFileName(p));
                        }
                        else r.Missing.Add(src + " (script)");
                    }
                    else if (src != null) NoteRemote(src, r);
                    else if (modern && IsJsType(s.Open)) s.Text = ModuleLinks(s.Text, baseDir, r);
                    else if (modern && IsImportMap(s.Open))
                    {
                        // the page's own import map: addresses of files of this PC become the files themselves
                        s.Text = Regex.Replace(s.Text, @"(:\s*)""((?:\.{0,2}/)[^""\n]+)""", delegate(Match m)
                        {
                            string nm = ModuleName(m.Groups[2].Value, baseDir, r);
                            return nm == null ? m.Value : m.Groups[1].Value + "\"" + ModuleUri(nm, r) + "\"";
                        });
                    }
                    if (defer) { s.Open = DropAttr(s.Open, "defer"); deferred.Add(s); }
                    else outSegs.Add(s);
                }
                else if (s.Kind == 3)
                {
                    s.Text = CssUrls(CssImports(s.Text, baseDir, r, 0), baseDir, r);
                    outSegs.Add(s);
                }
                else
                {
                    string t = s.Text;
                    t = Regex.Replace(t, @"<!DOCTYPE[^>]*>", "", IC);
                    t = Regex.Replace(t, @"<meta\b[^>]*\bcharset\s*=[^>]*>", "", IC);
                    t = Regex.Replace(t, @"<meta\b[^>]*http-equiv\s*=\s*[""']?(content-type|x-ua-compatible)[^>]*>", "", IC);
                    // A content security policy is written for the server the page came from ("only files of my own
                    // site"). Here the files are inside the page, which such a policy forbids: styles, scripts and
                    // pictures would all be refused. The page is a file of this presentation now, so the policy goes.
                    string noCsp = Regex.Replace(t, @"<meta\b[^>]*http-equiv\s*=\s*[""']?content-security-policy(-report-only)?\b[^>]*>", "", IC);
                    if (noCsp.Length != t.Length) { t = noCsp; r.Notes.Add("took out the page's Content-Security-Policy <meta> (written for a web server: it would refuse the files that are now inside the page)"); }
                    t = MarkupResources(t, baseDir, r);
                    s.Text = t;
                    outSegs.Add(s);
                }
            }
            if (deferred.Count > 0)
            {
                // before the last </body>, in their order; a page without one gets them at its end
                int at = -1, cut = -1;
                for (int i = outSegs.Count - 1; i >= 0 && at < 0; i--)
                {
                    if (outSegs[i].Kind != 0) continue;
                    MatchCollection mc = Regex.Matches(outSegs[i].Text, @"</body\s*>", IC);
                    if (mc.Count > 0) { at = i; cut = mc[mc.Count - 1].Index; }
                }
                if (at < 0) outSegs.AddRange(deferred);
                else
                {
                    string all = outSegs[at].Text;
                    outSegs[at].Text = all.Substring(0, cut);
                    outSegs.InsertRange(at + 1, deferred);
                    outSegs.Insert(at + 1 + deferred.Count, new Seg { Kind = 0, Text = all.Substring(cut) });
                }
                r.Notes.Add(deferred.Count + " deferred script(s) (<script defer src>) run at the end of the page, in their order");
            }
            if (r.SpriteMarkup.Count > 0)
            {
                // the SVG files that <use> elements point into: at the start of the body, taking no room
                string box = "<div style=\"position:absolute;width:0;height:0;overflow:hidden\" aria-hidden=\"true\" data-noshape>" + string.Join("", r.SpriteMarkup.ToArray()) + "</div>";
                bool put = false;
                foreach (var s in outSegs)
                {
                    if (s.Kind != 0) continue;
                    Match bm = Regex.Match(s.Text, @"<body\b[^>]*>", IC);
                    if (!bm.Success) continue;
                    s.Text = s.Text.Substring(0, bm.Index + bm.Length) + box + s.Text.Substring(bm.Index + bm.Length);
                    put = true; break;
                }
                if (!put) outSegs.Insert(0, new Seg { Kind = 0, Text = box });
            }
            if (modern && depth == 0) RuntimeBlock(outSegs, baseDir, r);
            // style blocks produced from <link> live inside markup text now: split again so they are handled as CSS
            segs = Split(Join(outSegs));
            st.Segs = segs;
            st.Doc = Join(segs).Trim();
            var scripts = new List<string>(); var mods = new List<bool>(); var styles = new List<string>(); var inl = new List<string>();
            foreach (var s in segs)
            {
                if (s.Kind == 2 && Attr(s.Open, "src") == null && IsJsType(s.Open) && s.Text.Trim().Length > 0)
                {
                    st.ScriptSegs.Add(s); scripts.Add(s.Text);
                    mods.Add((Attr(s.Open, "type") ?? "").Trim().ToLowerInvariant() == "module");
                }
                else if (s.Kind == 3)
                {
                    st.StyleSegs.Add(s);
                    string media = (Attr(s.Open, "media") ?? "").Trim();
                    string ml = media.ToLowerInvariant();
                    styles.Add(ml == "" || ml == "all" || ml == "screen" ? s.Text : "@media " + media + " {\n" + s.Text + "\n}");
                }
                else if (s.Kind == 0)
                {
                    foreach (Match m in StyleAttrRx.Matches(s.Text)) { string v = m.Groups[2].Value; inl.Add(AttrDecode(v.Substring(1, v.Length - 2))); }
                }
            }
            st.Scripts = scripts.ToArray(); st.ScriptIsModule = mods.ToArray(); st.Styles = styles.ToArray(); st.InlineStyles = inl.ToArray();
            // a first look with the rules, so that the caller can tell whether a conversion is worth starting
            // (on a copy in which the variables the simple resolver handles have been written out: they need no conversion)
            var probe = new List<Issue>();
            var copy = Split(st.Doc);
            InlineCssVars(copy, new PrepResult());
            Lint("<!DOCTYPE html>\n" + Join(copy), probe, null);
            foreach (var i in probe)
            {
                if (i.Severity != "error") continue;
                if (i.Rule.StartsWith("js-") && i.Rule != "js-module") st.NeedsJs = true;
                else if (i.Rule.StartsWith("css-")) st.NeedsCss = true;
                else if (i.Rule == "html-module" || i.Rule == "js-module") st.NeedsJs = true;
            }
            st.OptOut = Regex.IsMatch(html, @"<!--\s*ppt-html-convert\s*:\s*(off|no|false)\s*-->", IC);
            return st;
        }

        // Modern engine: the files the page loads while it runs, and the module files its scripts import.
        static void RuntimeBlock(List<Seg> outSegs, string baseDir, PrepResult r)
        {
            foreach (var s in outSegs)
            {
                if (s.Kind == 2 && IsJsType(s.Open)) RuntimeFiles(s.Text, baseDir, r);
                else if (s.Kind == 0) RuntimeAttrs(s.Text, baseDir, r);
            }
            // Every module script of the page starts with a mark: a comment with its number and "import.meta;", which
            // is nothing in a module and an error in a plain script. The content block of PowerPoint puts the scripts
            // of a page in as plain scripts; the mark stops a module script there as a whole and the loader of
            // assets\harness-modules.txt runs it as the module it is.
            int marked = 0;
            foreach (var s in outSegs)
            {
                if (s.Kind == 2 && (Attr(s.Open, "type") ?? "").Trim().ToLowerInvariant() == "module" && Attr(s.Open, "src") == null && s.Text.Trim().Length > 0)
                {
                    s.Text = "/*ih-m" + marked + "*/import.meta;" + s.Text;
                    marked++;
                }
            }
            var sb = new StringBuilder();
            if (r.Files.Count > 0 && FilesShim.Length > 0)
            {
                var names = new List<string>();
                sb.Append("<script>window.__ihFiles={");
                for (int i = 0; i < r.Files.Count; i++)
                {
                    if (i > 0) sb.Append(',');
                    sb.Append(JsString(r.Files[i][0])).Append(':').Append(JsString(r.Files[i][1]));
                    if (names.Count < 12) names.Add(r.Files[i][0]);
                }
                sb.Append("};</script><script>").Append(FilesShim).Append("</script>");
                r.Notes.Add(r.Files.Count + " file(s) that the page loads while it runs were put inside the page: " + string.Join(", ", names.ToArray()) + (r.Files.Count > names.Count ? ", ..." : ""));
            }
            if (r.Modules.Count > 0)
            {
                var entries = new StringBuilder();
                for (int i = 0; i < r.Modules.Count; i++)
                {
                    if (i > 0) entries.Append(',');
                    entries.Append(JsString(r.Modules[i][0])).Append(':').Append(JsString(r.Modules[i][1]));
                }
                entries.Append(',').Append(ModuleCheck);
                // one import map per page: the page's own one takes the entries, otherwise a new one is written
                bool merged = false;
                foreach (var s in outSegs)
                {
                    if (s.Kind != 2 || !IsImportMap(s.Open) || Attr(s.Open, "src") != null) continue;
                    Match im = Regex.Match(s.Text, @"""imports""\s*:\s*\{(\s*\})?");
                    if (im.Success) s.Text = s.Text.Substring(0, im.Index) + "\"imports\":{" + entries + (im.Groups[1].Success ? "}" : ",") + s.Text.Substring(im.Index + im.Length);
                    else
                    {
                        Match open = Regex.Match(s.Text, @"^\s*\{(\s*\})?");
                        if (!open.Success) continue;
                        s.Text = "{\"imports\":{" + entries + "}" + (open.Groups[1].Success ? "}" : ",") + s.Text.Substring(open.Index + open.Length);
                    }
                    merged = true; break;
                }
                if (!merged) sb.Append("<script type=\"importmap\">{\"imports\":{").Append(entries).Append("}}</script>");
                // the same table once more, for the places that do not keep an import map as an import map
                sb.Append("<script>window.__ihMap={").Append(entries).Append("};</script>");
                r.Notes.Add(r.Modules.Count + " module file(s) that the page's scripts import were put inside the page (an import map leads to them)");
            }
            if (r.Modules.Count > 0 || marked > 0) sb.Append(ModuleStart).Append(ModulesShim).Append("</script>");
            if (sb.Length == 0) return;
            // before everything of the page: at the start of <head>, or of the page when it has none
            string block = sb.ToString();
            foreach (var s in outSegs)
            {
                if (s.Kind != 0) continue;
                Match hm = Regex.Match(s.Text, @"<head\b[^>]*>", IC);
                if (!hm.Success) continue;
                s.Text = s.Text.Substring(0, hm.Index + hm.Length) + block + s.Text.Substring(hm.Index + hm.Length);
                return;
            }
            foreach (var s in outSegs)
            {
                if (s.Kind != 0) continue;
                Match hm = Regex.Match(s.Text, @"<html\b[^>]*>", IC);
                if (!hm.Success) continue;
                s.Text = s.Text.Substring(0, hm.Index + hm.Length) + block + s.Text.Substring(hm.Index + hm.Length);
                return;
            }
            outSegs.Insert(0, new Seg { Kind = 0, Text = block });
        }

        // Step 2 (optional): takes what the converter produced. A null entry means "leave as it is".
        // inlineV: for style attributes, the JSON the layout adapter reads (data-ih-v). tableJson: its rule table.
        public static void ApplyConversion(PrepState st, string[] scripts, string css, string[] inlineStyles, string[] inlineV, string tableJson, string[] allow, string[] notes)
        {
            var r = st.R;
            if (scripts != null)
            {
                for (int i = 0; i < st.ScriptSegs.Count && i < scripts.Length; i++)
                {
                    if (string.IsNullOrEmpty(scripts[i])) continue;
                    st.ScriptSegs[i].Text = "\n" + Regex.Replace(scripts[i], @"</script", "<\\/script", IC) + "\n";
                    st.ScriptsConverted = true;
                }
            }
            // module scripts without imports: IE11 ignores type="module", so they become plain scripts that run
            // where module scripts run (after the document has been parsed), in a scope of their own
            for (int i = 0; i < st.ScriptSegs.Count; i++)
            {
                if (!st.ScriptIsModule[i]) continue;
                var s = st.ScriptSegs[i];
                if (Regex.IsMatch(CodeOnlyJs(s.Text), @"\bimport\s*[\w{*(""']|\bexport\s+(default|function|class|\{|var|const|let)")) continue;
                string open = Regex.Replace(s.Open, @"\stype\s*=\s*(?:""[^""]*""|'[^']*'|[^\s>]+)", "", IC);
                st.Deferred += open + "(function () { \"use strict\";" + s.Text + "}());" + s.Close + "\n";
                s.Kind = 1; s.Text = "";
                st.ScriptsConverted = true;
                r.Notes.Add("converted: a module script without imports now runs as a plain script at the end of the page");
            }
            if (!string.IsNullOrEmpty(css) && st.StyleSegs.Count > 0)
            {
                st.StyleSegs[0].Open = "<style>";
                st.StyleSegs[0].Text = "\n" + css.Replace("</style", "<\\/style") + "\n";
                for (int i = 1; i < st.StyleSegs.Count; i++) { st.StyleSegs[i].Kind = 1; st.StyleSegs[i].Text = ""; }
            }
            if (inlineStyles != null)
            {
                int n = 0;
                foreach (var s in st.Segs)
                {
                    if (s.Kind != 0) continue;
                    s.Text = StyleAttrRx.Replace(s.Text, delegate(Match m)
                    {
                        int k = n++;
                        if (k >= inlineStyles.Length || string.IsNullOrEmpty(inlineStyles[k])) return m.Value;
                        string extra = (inlineV != null && k < inlineV.Length && !string.IsNullOrEmpty(inlineV[k])) ? " data-ih-v='" + inlineV[k].Replace("&", "&amp;").Replace("'", "&#39;") + "'" : "";
                        return m.Groups[1].Value + "\"" + AttrEncode(inlineStyles[k]) + "\"" + extra;
                    });
                }
            }
            st.TableJson = tableJson ?? "";
            st.Allow = allow ?? new string[0];
            st.Converted = true;
            if (notes != null) foreach (var x in notes) r.Notes.Add("converted: " + x);
        }

        // Adds CSS that is to sit in a style block of its own at the start of the head (used for embedded fonts).
        public static void AddCss(PrepState st, string css) { st.ExtraCss += css; }

        static string OneLine(string script) { return Regex.Replace(script.Replace("\r", ""), @"\n\s*", " ").Replace("</script", "<\\/script"); }

        // Step 3: the document skeleton, the harness blocks, the check against the IE11 rules, the helper scripts.
        // heavyPolyfills: the ES2015+ library (core-js), added when scripts were rewritten. adapter: the page-side
        // layout script, added when the converter left a table for it.
        public static PrepResult Finish(PrepState st, string harnessHead, string harnessTail, string polyfills, string heavyPolyfills, string adapter)
        {
            var r = st.R;
            var segs = st.Segs;
            if (!st.Converted) InlineCssVars(segs, r);
            string doc = Join(segs).Trim();

            // document skeleton
            segs = Split(doc);
            bool hasHtml = false, hasHead = false, hasBody = false;
            foreach (var s in segs)
            {
                if (s.Kind != 0) continue;
                if (Regex.IsMatch(s.Text, @"<html\b", IC)) hasHtml = true;
                if (Regex.IsMatch(s.Text, @"<head\b", IC)) hasHead = true;
                if (Regex.IsMatch(s.Text, @"<body\b", IC)) hasBody = true;
            }
            if (!hasHtml && !hasBody && !hasHead) doc = "<html>\n<head>\n</head>\n<body>\n" + doc + "\n</body>\n</html>";
            else
            {
                if (!hasHtml) doc = "<html>\n" + doc + "\n</html>";
                if (!hasHead) doc = ReplaceFirstInMarkup(doc, @"<html\b[^>]*>", delegate(string m) { return m + "\n<head>\n</head>"; });
                if (!hasBody)
                {
                    doc = ReplaceFirstInMarkup(doc, @"</head\s*>", delegate(string m) { return m + "\n<body>"; });
                    doc = ReplaceLastInMarkup(doc, @"</html\s*>", delegate(string m) { return "</body>\n" + m; });
                }
            }
            if (st.Deferred.Length > 0)
            {
                bool put = false;
                doc = ReplaceLastInMarkup(doc, @"</body\s*>", delegate(string m) { put = true; return st.Deferred + m; });
                if (!put) doc += st.Deferred;
            }
            if (st.ExtraCss.Length > 0)
                doc = ReplaceFirstInMarkup(doc, @"<head\b[^>]*>", delegate(string m) { return m + "\n<style>\n" + st.ExtraCss + "</style>"; });
            string head = harnessHead, tail = harnessTail;
            bool wantsAdapter = st.Converted && !string.IsNullOrEmpty(adapter) && ((st.TableJson.Length > 2) || doc.IndexOf("data-ih-v=", StringComparison.Ordinal) >= 0);
            if (wantsAdapter)
                tail = "<script>window.__ihAdapt=" + (st.TableJson.Length > 2 ? st.TableJson.Replace("</", "<\\/") : "[]") + ";</script><script>" + OneLine(adapter) + "</script>" + tail;
            var allow = new List<string>(st.Allow);
            bool heavy = st.ScriptsConverted && !string.IsNullOrEmpty(heavyPolyfills);
            if (heavy) { allow.Add("api-symbol"); allow.Add("api-map-set"); allow.Add("api-url-weakset"); }
            r.Html = Assemble(doc, head, tail);
            r.UsesViewportUnits = Regex.IsMatch(r.Html, @"\d(vw|vh|vmin)\b", IC);
            Lint(r.Html, r.Issues, allow);
            string perfShared;
            r.Issues.AddRange(PerfScan(st, out perfShared));     // what costs frames in the slide show (read from the page as written)
            if (perfShared != null) r.Notes.Add(perfShared);    // findings in files that an earlier page reported already

            // Functions that IE11 lacks but that can be supplied (find, includes, closest, Promise ...): add them
            // to the page instead of asking for a rewrite. Syntax and CSS cannot be supplied this way.
            var blocks = new StringBuilder();
            if (heavy)
            {
                blocks.Append("<script>" + heavyPolyfills.Replace("</script", "<\\/script") + "</script>");
                r.Notes.Add("converted: added the ES2015+ library functions (core-js) that rewritten scripts rely on");
            }
            if (!string.IsNullOrEmpty(polyfills))
            {
                var used = new List<string>();
                foreach (var i in r.Issues) if (Array.IndexOf(Polyfilled, i.Rule) >= 0 && !used.Contains(i.Rule)) used.Add(i.Rule);
                if (used.Count > 0)
                {
                    blocks.Append("<script>" + OneLine(polyfills) + "</script>");
                    r.Issues.RemoveAll(delegate(Issue i) { return Array.IndexOf(Polyfilled, i.Rule) >= 0; });
                    r.Notes.Add("added the IE11 helper functions (polyfills) because the page uses: " + string.Join(", ", used.ToArray()));
                }
            }
            if (blocks.Length > 0) r.Html = Assemble(doc, head + blocks.ToString(), tail);
            return r;
        }

        // The page for the modern engine (Edge WebView2 in the slide show, any current browser for the web version):
        // the page as it was written, with its local files pulled in and the embedded fonts, plus the harness of
        // that engine. Nothing is converted and nothing is checked against the IE11 rules.
        public static string FinishModern(PrepState st, string harnessHead, string harnessTail)
        {
            string doc = st.Doc.Trim();
            var segs = Split(doc);
            bool hasHtml = false, hasHead = false, hasBody = false;
            foreach (var s in segs)
            {
                if (s.Kind != 0) continue;
                if (Regex.IsMatch(s.Text, @"<html\b", IC)) hasHtml = true;
                if (Regex.IsMatch(s.Text, @"<head\b", IC)) hasHead = true;
                if (Regex.IsMatch(s.Text, @"<body\b", IC)) hasBody = true;
            }
            if (!hasHtml && !hasBody && !hasHead) doc = "<html>\n<head>\n</head>\n<body>\n" + doc + "\n</body>\n</html>";
            else
            {
                if (!hasHtml) doc = "<html>\n" + doc + "\n</html>";
                if (!hasHead) doc = ReplaceFirstInMarkup(doc, @"<html\b[^>]*>", delegate(string m) { return m + "\n<head>\n</head>"; });
                if (!hasBody)
                {
                    doc = ReplaceFirstInMarkup(doc, @"</head\s*>", delegate(string m) { return m + "\n<body>"; });
                    doc = ReplaceLastInMarkup(doc, @"</html\s*>", delegate(string m) { return "</body>\n" + m; });
                }
            }
            if (st.ExtraCss.Length > 0)
                doc = ReplaceFirstInMarkup(doc, @"<head\b[^>]*>", delegate(string m) { return m + "\n<style>\n" + st.ExtraCss + "</style>"; });
            // What costs frames in the slide show. The report of this engine prints the notes of a page, one per
            // line (lib\modern.ps1), so the warn lines travel as the further lines of one note.
            st.R.Notes.RemoveAll(delegate(string x) { return x.StartsWith(PerfNote, StringComparison.Ordinal) || x.IndexOf(PerfSharedNote, StringComparison.Ordinal) > 0; });
            string shared;
            string[] perf = PerfLines(st, out shared);
            if (perf.Length > 0)
            {
                int found = 0;
                foreach (string x in perf) if (x.StartsWith("    warn ", StringComparison.Ordinal)) found++;
                st.R.Notes.Add(PerfNote + found + " finding(s) in the page source that cost frames there (a page fills the screen: devicePixelRatio is 3 on a 4K display). They are hints, not measurements: smooth.ps1 measures." + Environment.NewLine + string.Join(Environment.NewLine, perf));
            }
            if (shared != null) st.R.Notes.Add(shared);     // findings in files that an earlier page reported already
            return Assemble(doc, harnessHead, harnessTail);
        }

        // Rules whose findings are covered by assets\polyfills-ie11.txt.
        static readonly string[] Polyfilled = { "api-static", "api-string-array", "api-find", "api-dom", "api-remove", "api-nodelist-foreach", "api-event-ctor", "api-classlist", "api-promise" };

        static string Assemble(string doc, string harnessHead, string harnessTail)
        {
            doc = ReplaceFirstInMarkup(doc, @"<head\b[^>]*>", delegate(string m) { return m + XUa + HeadOpen + harnessHead + HeadClose; });
            bool tailDone = false;
            doc = ReplaceLastInMarkup(doc, @"</body\s*>", delegate(string m) { tailDone = true; return TailOpen + harnessTail + TailClose + m; });
            if (!tailDone) doc = doc + TailOpen + harnessTail + TailClose;
            return "<!DOCTYPE html>\n" + doc + "\n";
        }

        delegate string Rep(string match);

        static string ReplaceFirstInMarkup(string doc, string pattern, Rep rep)
        {
            var segs = Split(doc);
            foreach (var s in segs)
            {
                if (s.Kind != 0) continue;
                Match m = Regex.Match(s.Text, pattern, IC);
                if (!m.Success) continue;
                s.Text = s.Text.Substring(0, m.Index) + rep(m.Value) + s.Text.Substring(m.Index + m.Length);
                break;
            }
            return Join(segs);
        }

        static string ReplaceLastInMarkup(string doc, string pattern, Rep rep)
        {
            var segs = Split(doc);
            for (int i = segs.Count - 1; i >= 0; i--)
            {
                var s = segs[i];
                if (s.Kind != 0) continue;
                MatchCollection mc = Regex.Matches(s.Text, pattern, IC);
                if (mc.Count == 0) continue;
                Match m = mc[mc.Count - 1];
                s.Text = s.Text.Substring(0, m.Index) + rep(m.Value) + s.Text.Substring(m.Index + m.Length);
                break;
            }
            return Join(segs);
        }

        // Removes the harness blocks (and the X-UA meta that goes with them) from a prepared document.
        public static string StripHarness(string doc)
        {
            doc = Regex.Replace(doc, Regex.Escape(XUa) + Regex.Escape(HeadOpen) + @"[\s\S]*?" + Regex.Escape(HeadClose), "");
            doc = Regex.Replace(doc, Regex.Escape(HeadOpen) + @"[\s\S]*?" + Regex.Escape(HeadClose), "");
            doc = Regex.Replace(doc, Regex.Escape(TailOpen) + @"[\s\S]*?" + Regex.Escape(TailClose), "");
            return doc;
        }

        // Swaps the harness of a prepared document for another one (e.g. the web viewer's).
        public static string SwapHarness(string doc, string harnessHead, string harnessTail)
        {
            doc = Regex.Replace(doc, Regex.Escape(HeadOpen) + @"[\s\S]*?" + Regex.Escape(HeadClose), delegate(Match m) { return HeadOpen + harnessHead + HeadClose; });
            doc = Regex.Replace(doc, Regex.Escape(TailOpen) + @"[\s\S]*?" + Regex.Escape(TailClose), delegate(Match m) { return TailOpen + harnessTail + TailClose; });
            return doc;
        }

        // ------------------------------------------------------------------ lint

        static int LineOf(string text, int index)
        {
            int n = 1;
            for (int i = 0; i < index && i < text.Length; i++) if (text[i] == '\n') n++;
            return n;
        }

        // The same for indexes that come in rising order (the matches of one pattern): counts on from the last one
        // instead of from the start of the text each time. pos and line start as 0 and 1.
        static int LineOf(string text, int index, ref int pos, ref int line)
        {
            if (index < pos) { pos = 0; line = 1; }
            for (; pos < index && pos < text.Length; pos++) if (text[pos] == '\n') line++;
            return line;
        }

        static string Snip(string text, int index)
        {
            int a = text.LastIndexOf('\n', Math.Max(0, Math.Min(index, text.Length - 1)));
            int b = text.IndexOf('\n', Math.Min(index, text.Length));
            if (b < 0) b = text.Length;
            string line = text.Substring(a + 1, b - a - 1).Trim();
            if (line.Length > 110)
            {
                int rel = index - (a + 1);
                int from = Math.Max(0, Math.Min(line.Length - 110, rel - 40));
                line = (from > 0 ? "..." : "") + line.Substring(from, Math.Min(110, line.Length - from)) + "...";
            }
            return line;
        }

        // Blanks strings, comments and regular expression literals of JavaScript, keeping length and line breaks.
        // A template literal is kept as a pair of back ticks so that the rule for it can fire.
        static string CodeOnlyJs(string js) { return CodeOnlyJs(js, false); }

        // keepStrings: only comments and regular expression literals are blanked (the performance rules look for names inside strings).
        static string CodeOnlyJs(string js, bool keepStrings)
        {
            var sb = new StringBuilder(js);
            int i = 0; int n = js.Length; char prevSig = '\0'; string prevWord = "";
            while (i < n)
            {
                char c = js[i];
                if (c == '/' && i + 1 < n && js[i + 1] == '/')
                {
                    while (i < n && js[i] != '\n') { sb[i] = ' '; i++; }
                    continue;
                }
                if (c == '/' && i + 1 < n && js[i + 1] == '*')
                {
                    int e = js.IndexOf("*/", i + 2, StringComparison.Ordinal);
                    if (e < 0) e = n - 2;
                    for (int k = i; k < e + 2 && k < n; k++) if (js[k] != '\n') sb[k] = ' ';
                    i = e + 2; continue;
                }
                if (c == '"' || c == '\'' || c == '`')
                {
                    int k = i + 1;
                    while (k < n && js[k] != c)
                    {
                        if (js[k] == '\\') { if (!keepStrings) sb[k] = ' '; k++; if (k < n && js[k] != '\n' && !keepStrings) sb[k] = ' '; k++; continue; }
                        if (js[k] == '\n' && c != '`') break;
                        if (js[k] != '\n' && !keepStrings) sb[k] = ' ';
                        k++;
                    }
                    i = k + 1; prevSig = c; prevWord = ""; continue;
                }
                if (c == '/')
                {
                    bool regex = prevSig == '\0' || "(,=:[!&|?{};+-*%<>~^".IndexOf(prevSig) >= 0 || prevWord == "return" || prevWord == "typeof" || prevWord == "case" || prevWord == "in" || prevWord == "of" || prevWord == "void" || prevWord == "delete";
                    if (regex)
                    {
                        int k = i + 1; bool cls = false;
                        while (k < n && js[k] != '\n')
                        {
                            if (js[k] == '\\') { sb[k] = ' '; k++; if (k < n) sb[k] = ' '; k++; continue; }
                            if (js[k] == '[') cls = true;
                            else if (js[k] == ']') cls = false;
                            else if (js[k] == '/' && !cls) break;
                            sb[k] = ' ';
                            k++;
                        }
                        i = k + 1; prevSig = 'x'; prevWord = ""; continue;
                    }
                }
                if (char.IsLetterOrDigit(c) || c == '_' || c == '$')
                {
                    int k = i;
                    while (k < n && (char.IsLetterOrDigit(js[k]) || js[k] == '_' || js[k] == '$')) k++;
                    prevWord = js.Substring(i, k - i); prevSig = 'x'; i = k; continue;
                }
                if (!char.IsWhiteSpace(c)) { prevSig = c; prevWord = ""; }
                i++;
            }
            return sb.ToString();
        }

        class Rule { public string Sev, Id, Pattern, Msg; public Regex Rx; public Rule(string s, string id, string p, string m) { Sev = s; Id = id; Pattern = p; Msg = m; Rx = new Regex(p); } }

        static readonly Rule[] JsRules = new[]
        {
            new Rule("error", "js-arrow", @"=>", "Arrow functions are a syntax error in IE11: write function(){...}."),
            new Rule("error", "js-template", @"`", "Template literals (back ticks) are a syntax error in IE11: join strings with +."),
            new Rule("error", "js-let-const", @"\b(let|const)\s+[\w$\[{]", "let / const: use var (inside loops, pass the value through a function to keep it)."),
            new Rule("error", "js-class", @"\bclass\s+[A-Za-z_$][\w$]*\s*(extends\s+[\w$.]+\s*)?\{", "class syntax is not supported: use a constructor function and prototype."),
            new Rule("error", "js-async", @"\basync\s+function|\basync\s*\(|\bawait\s", "async / await are not supported."),
            new Rule("error", "js-spread", @"\.\.\.", "Spread / rest (...) is not supported: use apply, concat or arguments."),
            new Rule("error", "js-for-of", @"\bfor\s*\([^)]*\sof\s", "for...of is not supported: use an index loop."),
            new Rule("error", "js-optional-chain", @"\?\.(?=[A-Za-z_$(\[])", "Optional chaining (?.) is not supported."),
            new Rule("error", "js-nullish", @"\?\?", "The ?? operator is not supported: use an explicit null check."),
            new Rule("error", "js-exponent", @"\*\*", "The ** operator is not supported: use Math.pow."),
            new Rule("error", "js-destructure", @"\bvar\s*[\[{]", "Destructuring is not supported."),
            new Rule("error", "js-module", @"\bimport\s+[\w{*""']|\bexport\s+(default|function|class|\{|var)", "ES modules are not supported: use one plain script."),
            new Rule("error", "api-fetch", @"\bfetch\s*\(", "fetch does not exist in IE11 (XMLHttpRequest does; pages run from a local file, so keep data inline)."),
            new Rule("error", "api-promise", @"\bPromise\b", "Promise does not exist in IE11: use callbacks or include a polyfill."),
            new Rule("error", "api-symbol", @"\bSymbol\b", "Symbol does not exist in IE11."),
            new Rule("error", "api-static", @"\b(Array\.from|Array\.of|Object\.assign|Object\.entries|Object\.values|Object\.fromEntries|Number\.isFinite|Number\.isNaN|Number\.isInteger|Number\.parseFloat|Number\.parseInt|Math\.sign|Math\.trunc|Math\.log2|Math\.log10|Math\.hypot|Math\.cbrt)\b", "This built-in function does not exist in IE11: write it out or add a small polyfill."),
            new Rule("error", "api-string-array", @"\.(includes|startsWith|endsWith|padStart|padEnd|repeat|findIndex|flatMap|flat|at)\s*\(", "This string / array method does not exist in IE11 (use indexOf, a loop, etc.)."),
            new Rule("error", "api-find", @"\.find\s*\(", "Array.prototype.find does not exist in IE11: use a loop or filter(...)[0]."),
            new Rule("error", "api-dom", @"\.(closest|append|prepend|before|after|replaceWith|replaceChildren|toggleAttribute|getAttributeNames)\s*\(", "This DOM method does not exist in IE11 (use appendChild / insertBefore / parentNode loops)."),
            new Rule("error", "api-remove", @"\.remove\s*\(\s*\)", "element.remove() does not exist in IE11: use el.parentNode.removeChild(el)."),
            new Rule("error", "api-nodelist-foreach", @"(querySelectorAll\s*\([^)]*\)|\.childNodes|\.children)\s*\.forEach\s*\(", "NodeList / HTMLCollection has no forEach in IE11: use an index loop."),
            new Rule("error", "api-event-ctor", @"\bnew\s+(CustomEvent|Event)\s*\(", "Event constructors do not work in IE11: use document.createEvent."),
            new Rule("error", "api-event-ctor-input", @"\bnew\s+(MouseEvent|KeyboardEvent|PointerEvent|InputEvent|TouchEvent)\s*\(", "This event constructor does not work in IE11: use document.createEvent and init...Event."),
            new Rule("error", "api-missing-class", @"\bnew\s+(IntersectionObserver|ResizeObserver|Proxy|AbortController|TextEncoder|TextDecoder)\b", "This class does not exist in IE11."),
            new Rule("error", "api-url-weakset", @"\bnew\s+(URLSearchParams|URL|WeakSet)\b", "This class does not exist in IE11."),
            new Rule("warn", "css-var-js", @"(setProperty|getPropertyValue)\(\s*[""']--", "CSS variables are settled when the page is built: reading or changing them from script has no effect in IE11. Toggle classes instead."),
            new Rule("warn", "api-storage", @"\b(localStorage|sessionStorage)\b", "Web storage is not available for pages opened from a local file in IE11: keep state in variables."),
            new Rule("warn", "api-classlist", @"\.classList\.(add|remove)\s*\([^)]*,|\.classList\.toggle\s*\([^)]*,|\.classList\.replace\s*\(", "IE11 classList: one class per add/remove call, toggle has no second argument, no replace."),
            new Rule("warn", "api-key", @"\.key\s*===?\s*[""']|\.code\s*===?\s*[""']|[""']\s*===?\s*[\w$.]+\.(key|code)\b", "event.key uses old names in IE11 (Left, Right, Up, Down, Esc, Spacebar) and event.code does not exist: compare event.keyCode."),
            new Rule("warn", "api-touch", @"\b(touchstart|touchmove|touchend)\b", "Touch events do not exist in IE11: also handle mouse (or pointer) events."),
            new Rule("warn", "api-map-set", @"\bnew\s+(Map|Set|WeakMap)\s*\(\s*[^)\s]", "IE11 Map / Set ignore constructor arguments and have no iterators: fill them with set() / add()."),
        };

        static readonly Rule[] CssRules = new[]
        {
            new Rule("error", "css-var", @"var\(\s*--", "CSS variables are not supported in IE11: write the value itself. (They are resolved automatically only when each one is defined once in :root, html or body.)"),
            new Rule("error", "css-var-decl", @"(?<![\w-])--[\w-]+\s*:", "CSS variable definition: not supported in IE11."),
            new Rule("error", "css-grid", @"display\s*:\s*(inline-)?grid|(?<![\w-])grid-(template|area|column|row|auto|gap)", "CSS grid is not supported in IE11: use floats, inline-block, tables, absolute positions or flexbox."),
            new Rule("error", "css-gap", @"(?<![\w-])(gap|row-gap|column-gap)\s*:", "gap is not supported in IE11 (also not for flexbox): use margins. (column-gap of multi-column layout is fine.)"),
            new Rule("warn", "css-flex", @"display\s*:\s*(inline-)?flex", "Flexbox works in IE11 with quirks: give flex items an explicit flex: 1 1 auto or a width, avoid min-height on the container, no gap. Check the preview picture."),
            new Rule("error", "css-sticky", @"position\s*:\s*sticky", "position: sticky is not supported in IE11."),
            new Rule("error", "css-object-fit", @"(?<![\w-])object-(fit|position)\s*:", "object-fit is not supported in IE11: use a background-image with background-size."),
            new Rule("error", "css-aspect-ratio", @"(?<![\w-])aspect-ratio\s*:", "aspect-ratio is not supported in IE11: set width and height."),
            new Rule("error", "css-math-fn", @"(?<![\w-])(clamp|min|max)\s*\(", "clamp() / min() / max() are not supported in IE11: use a fixed value or calc()."),
            new Rule("error", "css-inset", @"(?<![\w-])inset\s*:", "inset is not supported in IE11: write top / right / bottom / left."),
            new Rule("error", "css-selector", @":(is|where|has|focus-visible|focus-within)\b", "This selector is not supported in IE11 and makes the whole rule be ignored."),
            new Rule("error", "css-backdrop", @"backdrop-filter\s*:", "backdrop-filter is not supported in IE11."),
            new Rule("warn", "css-conic", @"conic-gradient\(", "conic-gradient is not supported in IE11 (the background is not drawn): use an SVG or a linear / radial gradient."),
            new Rule("error", "css-filter", @"(?<![\w-])filter\s*:\s*(blur|brightness|contrast|drop-shadow|grayscale|hue-rotate|invert|opacity|saturate|sepia)\s*\(", "CSS filter functions are not supported in IE11."),
            new Rule("error", "css-blend", @"(mix-blend-mode|background-blend-mode)\s*:", "Blend modes are not supported in IE11."),
            new Rule("error", "css-clip-path", @"(?<![\w-])clip-path\s*:", "clip-path is not supported in IE11 on HTML elements."),
            new Rule("warn", "css-supports", @"@supports\b", "@supports is not understood by IE11: everything inside the block is ignored."),
            new Rule("error", "css-at-rule", @"@(container|layer|property)\b", "This at-rule is not supported in IE11."),
            new Rule("warn", "css-unit", @"\d(vmax|svh|svw|dvh|dvw|lvh|lvw)\b", "This unit is missing or unreliable in IE11 (vmax, dynamic viewport units): use vw / vh / px / rem."),
            new Rule("warn", "css-hex-alpha", @"#[0-9a-fA-F]{8}(?![0-9a-fA-F])", "8-digit hex colours are not supported in IE11: use rgba()."),
            new Rule("warn", "css-user-select", @"(?<![\w-])user-select\s*:", "user-select needs the -ms- prefix in IE11 (add -ms-user-select)."),
            new Rule("warn", "perf-transition-all", @"transition(-property)?\s*:\s*all\b", "transition: all also animates sizes and shadows, which the slide show engine repaints slowly: name the properties (opacity, transform, background-color)."),
            new Rule("warn", "perf-shadow-blur", @"box-shadow\s*:[^;{}]*?(?<![\w.-])-?\d+(?:\.\d+)?(?:px)?\s+-?\d+(?:\.\d+)?(?:px)?\s+(?:[4-9]\d|\d{3,})(?:\.\d+)?px", "A shadow blurred by 40px or more is repainted whenever something near it changes: keep the blur under 30px (or drop the shadow) on anything that moves, fades or sits next to moving content."),
            new Rule("warn", "css-place", @"(?<![\w-])place-(items|content|self)\s*:", "place-* shorthands are not supported in IE11."),
        };

        static readonly Rule[] HtmlRules = new[]
        {
            new Rule("error", "html-module", @"<script\b[^>]*type\s*=\s*[""']?module", "Module scripts do not run in IE11."),
            new Rule("error", "html-template", @"<template\b", "<template> is not supported in IE11 (its content is shown as normal markup)."),
            new Rule("warn", "html-element", @"<(details|dialog|picture|slot|datalist|meter|output)\b", "This element has no built-in behaviour in IE11."),
            new Rule("warn", "html-input-type", @"<input\b[^>]*type\s*=\s*[""']?(date|color|datetime-local|month|week|time)\b", "This input type is a plain text box in IE11."),
            new Rule("warn", "html-range", @"<input\b[^>]*type\s*=\s*[""']?range\b", "IE11 fires 'change' (not 'input') while a range slider is dragged: listen to both events."),
            new Rule("warn", "html-media", @"<(video|audio)\b", "Video / audio depends on the codecs of the PC and is missing from the static picture; test on the presentation PC."),
        };

        static void Apply(Rule[] rules, string scan, string original, int offsetLine, List<Issue> issues, HashSet<string> allow)
        {
            foreach (var rule in rules)
            {
                if (allow.Contains(rule.Id)) continue;
                if (rule.Id == "css-user-select" && scan.IndexOf("-ms-user-select", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                MatchCollection mc = rule.Rx.Matches(scan);
                if (mc.Count == 0) continue;
                var lines = new List<int>();
                int count = 0, lp = 0, ll = 1; string snippet = null;
                foreach (Match m in mc)
                {
                    if (rule.Id == "css-gap" && Regex.IsMatch(Snip(original, m.Index), @"column-count|columns\s*:", IC)) continue;
                    count++;
                    int ln = offsetLine + LineOf(scan, m.Index, ref lp, ref ll) - 1;
                    if (lines.Count == 0 || lines[lines.Count - 1] != ln) lines.Add(ln);      // rising order: a line seen before is the last one
                    if (snippet == null) snippet = Snip(original, m.Index);
                }
                if (count == 0) continue;
                // one entry per rule and place in the page (style block, script block ...): all line numbers, first line shown
                var sb = new StringBuilder();
                for (int k = 0; k < lines.Count && k < 12; k++) { if (k > 0) sb.Append(", "); sb.Append(lines[k]); }
                if (lines.Count > 12) sb.Append(", ... (" + lines.Count + " lines)");
                issues.Add(new Issue { Severity = rule.Sev, Rule = rule.Id, Message = rule.Msg, Line = lines[0], Lines = sb.ToString(), Count = count, Snippet = snippet });
            }
        }

        // Finds constructs that the IE11 engine does not support. A page can switch rules off with a comment:
        //   <!-- ppt-html-allow: api-promise api-find -->   (e.g. after adding a polyfill)
        public static void Lint(string doc, List<Issue> issues, IEnumerable<string> extraAllow = null)
        {
            var allow = new HashSet<string>();
            if (extraAllow != null) foreach (string id in extraAllow) allow.Add(id);
            foreach (Match m in Regex.Matches(doc, @"ppt-html-allow\s*:\s*([\w\s,-]+)", IC))
                foreach (string id in m.Groups[1].Value.Split(new[] { ' ', ',', '\n', '\t' }, StringSplitOptions.RemoveEmptyEntries)) allow.Add(id.Trim().TrimEnd('-'));
            string body = Regex.Replace(doc, @"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", delegate(Match m) { return new string(' ', m.Length); });
            // blank the harness blocks (keep length) so that they are not checked
            body = Regex.Replace(body, Regex.Escape(HeadOpen) + @"[\s\S]*?" + Regex.Escape(HeadClose) + "|" + Regex.Escape(TailOpen) + @"[\s\S]*?" + Regex.Escape(TailClose), delegate(Match m) { return Regex.Replace(m.Value, @"[^\n]", " "); });
            int pos = 0;
            var markup = new StringBuilder();
            foreach (Match m in SegRx.Matches(body))
            {
                markup.Append(body, pos, m.Index - pos);
                string t = m.Value;
                int line = LineOf(body, m.Index);
                if (t.StartsWith("<!--")) { markup.Append(Regex.Replace(t, @"[^\n]", " ")); }
                else
                {
                    int gt = t.IndexOf('>');
                    int lt = t.LastIndexOf("</", StringComparison.Ordinal);
                    string open = t.Substring(0, gt + 1), inner = t.Substring(gt + 1, lt - gt - 1);
                    int innerLine = line + LineOf(open, open.Length) - 1;
                    bool script = (t[1] == 's' || t[1] == 'S') && (t[2] == 'c' || t[2] == 'C');
                    if (script)
                    {
                        string type = (Attr(open, "type") ?? "").ToLowerInvariant();
                        bool js = type == "" || type.Contains("javascript") || type.Contains("ecmascript") || type == "module";
                        if (js) Apply(JsRules, CodeOnlyJs(inner), inner, innerLine, issues, allow);
                    }
                    else Apply(CssRules, BlankCssComments(inner), inner, innerLine, issues, allow);
                    markup.Append(open);
                    markup.Append(Regex.Replace(inner, @"[^\n]", " "));
                    markup.Append(t.Substring(lt));
                }
                pos = m.Index + m.Length;
            }
            markup.Append(body, pos, body.Length - pos);
            string mk = markup.ToString();
            Apply(HtmlRules, mk, mk, 1, issues, allow);
            // style attributes and inline event handlers
            int lp = 0, ll = 1;
            foreach (Match m in Regex.Matches(mk, @"\sstyle\s*=\s*(""[^""]*""|'[^']*')", IC))
                Apply(CssRules, m.Groups[1].Value, m.Groups[1].Value, LineOf(mk, m.Index, ref lp, ref ll), issues, allow);
            foreach (Match m in Regex.Matches(mk, @"\son[a-z]+\s*=\s*""([^""]*)""", IC))
                Apply(JsRules, CodeOnlyJs(m.Groups[1].Value), m.Groups[1].Value, LineOf(mk, m.Index, ref lp, ref ll), issues, allow);
            issues.Sort(delegate(Issue a, Issue b) { int c = string.CompareOrdinal(a.Severity, b.Severity); return c != 0 ? c : a.Line.CompareTo(b.Line); });
        }

        // ------------------------------------------------------------------ what costs frames in the slide show
        // The slide show gives a page the whole screen: a 1280 px wide page on a 4K display runs at devicePixelRatio 3,
        // nine times the pixels of its CSS size. The rules below look for the few constructs that were measured to cost
        // frames there. They read the page as its author wrote it (the page file plus the local style sheets and scripts
        // it links; not the kit, not minified libraries), so line numbers are those of the source files, for either
        // engine. Only what is certain is reported: a warning that is often wrong is not read at all.
        // A page switches a rule off like any other:  <!-- ppt-html-allow: perf-blend -->

        const string PerfNote = "heavy in the slide show: ";
        const string PerfDoc = " (references/smooth.md)";

        class PerfPart
        {
            public string File = "";   // "" = the page itself, otherwise the name of a linked file
            public string Full = "";   // ... and its full path
            public bool Js;
            public string Text;        // as written
            public string Scan;        // CSS: comments blanked. JavaScript: comments, strings and regular expressions blanked
            public string Soft;        // JavaScript: only comments and regular expressions blanked (strings kept)
            public int Line = 1;       // line of the first character in its file
        }

        class PerfHit { public string Id, Msg, File, Full, Snippet; public List<int> Lines = new List<int>(); public int Count; }

        // A local file the page links is read by the performance rules, unless it belongs to the kit or is a library.
        static void NotePulled(PrepResult r, string path, string kind, string text)
        {
            try
            {
                if (text == null || text.Length > 300000) return;
                string dir = Path.GetFileName(Path.GetDirectoryName(path) ?? "");
                if (string.Equals(dir, "kit", StringComparison.OrdinalIgnoreCase)) return;
                r.Pulled.Add(new[] { Path.GetFileName(path), kind, text.Replace("\r\n", "\n").Replace('\r', '\n'), Path.GetFullPath(path) });
            }
            catch { }
        }

        // Lines longer than 2000 characters are minified code or data: they are not looked at.
        static string BlankLongLines(string s)
        {
            if (s.Length <= 2000) return s;
            var sb = new StringBuilder(s.Length);
            int a = 0;
            while (a <= s.Length)
            {
                int b = s.IndexOf('\n', a);
                if (b < 0) b = s.Length;
                if (b - a > 2000) sb.Append(' ', b - a); else sb.Append(s, a, b - a);
                if (b < s.Length) sb.Append('\n');
                a = b + 1;
            }
            return sb.ToString();
        }

        static void AddPerfPart(List<PerfPart> parts, string file, bool js, string text, int line, string full = "")
        {
            if (text == null || text.Trim().Length == 0) return;
            text = BlankLongLines(text);
            var p = new PerfPart { File = file, Full = full, Js = js, Text = text, Line = line };
            if (js) { p.Scan = CodeOnlyJs(text, false); p.Soft = CodeOnlyJs(text, true); }
            else { p.Scan = BlankCssComments(text); p.Soft = p.Scan; }
            parts.Add(p);
        }

        // The style sheets, style attributes and scripts of the page as written, each with the line it starts on.
        static List<PerfPart> PerfParts(PrepState st, out string markupOnly)
        {
            var parts = new List<PerfPart>();
            string src = Regex.Replace(st.Source ?? "", @"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", delegate(Match m) { return new string(' ', m.Length); });
            int pos = 0;
            var markup = new StringBuilder();
            foreach (Match m in SegRx.Matches(src))
            {
                markup.Append(src, pos, m.Index - pos);
                string t = m.Value;
                if (!t.StartsWith("<!--"))
                {
                    int gt = t.IndexOf('>');
                    int lt = t.LastIndexOf("</", StringComparison.Ordinal);
                    string open = t.Substring(0, gt + 1), inner = t.Substring(gt + 1, lt - gt - 1);
                    int line = LineOf(src, m.Index + gt + 1);
                    bool script = (t[1] == 's' || t[1] == 'S') && (t[2] == 'c' || t[2] == 'C');
                    if (!script) AddPerfPart(parts, "", false, inner, line);
                    else if (IsJsType(open) && Attr(open, "src") == null) AddPerfPart(parts, "", true, inner, line);
                }
                markup.Append(Regex.Replace(t, @"[^\n]", " "));
                pos = m.Index + m.Length;
            }
            markup.Append(src, pos, src.Length - pos);
            markupOnly = markup.ToString();
            int lp = 0, ll = 1;
            foreach (Match m in StyleAttrRx.Matches(markupOnly))
            {
                string v = m.Groups[2].Value;
                AddPerfPart(parts, "", false, AttrDecode(v.Substring(1, v.Length - 2)), LineOf(markupOnly, m.Groups[2].Index, ref lp, ref ll));
            }
            foreach (var f in st.R.Pulled) AddPerfPart(parts, f[0], f[1] == "js", f[2], 1, f[3]);
            return parts;
        }

        static void Hit(List<PerfHit> hits, string id, string msg, PerfPart p, int index)
        {
            PerfHit h = null;
            foreach (var x in hits) if (x.Id == id && x.File == p.File) { h = x; break; }
            if (h == null) { h = new PerfHit { Id = id, Msg = msg, File = p.File, Full = p.Full }; hits.Add(h); }
            int ln = p.Line + LineOf(p.Scan, index) - 1;
            if (h.Lines.Count == 0 || ln < h.Lines[0]) h.Snippet = Snip(p.Text, index);    // the line shown is the first one
            if (!h.Lines.Contains(ln)) { h.Lines.Add(ln); h.Lines.Sort(); }
            h.Count++;
        }

        static readonly Regex KeyframesRx = new Regex(@"@(?:-webkit-)?keyframes\s+[\w-]+\s*\{", IC);
        static readonly Regex BlurFilterRx = new Regex(@"(?<![\w-])filter\s*:[^;{}]*\bblur\s*\(", IC);

        // The text ranges { start, end } that lie inside @keyframes blocks.
        static List<int[]> KeyframeRanges(string css)
        {
            var list = new List<int[]>();
            foreach (Match m in KeyframesRx.Matches(css))
            {
                int depth = 1, i = m.Index + m.Length;
                while (i < css.Length && depth > 0) { char c = css[i]; if (c == '{') depth++; else if (c == '}') depth--; i++; }
                list.Add(new[] { m.Index + m.Length, i });
            }
            return list;
        }

        static bool InRanges(List<int[]> ranges, int index)
        {
            foreach (var r in ranges) if (index >= r[0] && index < r[1]) return true;
            return false;
        }

        // The rule a declaration sits in: { selector, body }. A style attribute has no braces: { "", all of it }.
        static string[] RuleAround(string css, int index)
        {
            int depth = 0, open = -1;
            for (int i = Math.Min(index, css.Length) - 1; i >= 0; i--)
            {
                char c = css[i];
                if (c == '}') depth++;
                else if (c == '{') { if (depth == 0) { open = i; break; } depth--; }
            }
            if (open < 0) return new[] { "", css };
            int selStart = open - 1;
            while (selStart >= 0 && css[selStart] != '{' && css[selStart] != '}' && css[selStart] != ';') selStart--;
            int end = open + 1; depth = 1;
            while (end < css.Length && depth > 0) { char c = css[end]; if (c == '{') depth++; else if (c == '}') depth--; end++; }
            return new[] { css.Substring(selStart + 1, open - selStart - 1).Trim(), css.Substring(open + 1, Math.Max(0, end - open - 2)) };
        }

        // What two selectors can have in common: their classes and ids (their element names when there are none).
        static List<string> SelTokens(string sel)
        {
            var list = new List<string>();
            foreach (Match m in Regex.Matches(sel, @"(?<![\w:-])[.#][A-Za-z_][\w-]*")) if (!list.Contains(m.Value)) list.Add(m.Value);
            if (list.Count == 0)
                foreach (Match m in Regex.Matches(sel, @"(?<![\w:.#-])[A-Za-z][\w-]*"))
                {
                    string t = m.Value.ToLowerInvariant();
                    if (t != "html" && t != "body" && !list.Contains(t)) list.Add(t);
                }
            return list;
        }

        // The names under which a script keeps the ratio: "var dpr = window.devicePixelRatio || 1", "{ dpr: devicePixelRatio }".
        static List<string> RatioNames(string code)
        {
            var names = new List<string>();
            names.Add("devicePixelRatio");
            foreach (Match m in Regex.Matches(code, @"\bdevicePixelRatio\b"))
            {
                int s = m.Index;
                while (s > 0 && ";{}\n".IndexOf(code[s - 1]) < 0) s--;
                string seg = code.Substring(s, m.Index - s);
                int depth = 0, cut = 0;
                for (int i = 0; i < seg.Length; i++)
                {
                    char c = seg[i];
                    if (c == '(' || c == '[') depth++;
                    else if (c == ')' || c == ']') { if (depth > 0) depth--; }
                    else if (c == ',' && depth == 0) cut = i + 1;
                }
                Match a = Regex.Match(seg.Substring(cut), @"^\s*(?:(?:var|let|const)\s+)?(?:[\w$]+\s*\.\s*)*([A-Za-z_$][\w$]*)\s*(?:=(?!=)|:)");
                if (!a.Success) continue;
                string v = a.Groups[1].Value;
                if (v == "width" || v == "height" || names.Contains(v)) continue;
                names.Add(v);
            }
            return names;
        }

        // perf-canvas-dpr: a script that draws on a canvas and sizes it by devicePixelRatio with no upper limit.
        static void CanvasDpr(List<PerfHit> hits, PerfPart p)
        {
            string code = p.Scan;
            if (code.IndexOf("devicePixelRatio", StringComparison.Ordinal) < 0) return;
            if (!Regex.IsMatch(code, @"getContext\s*\(|setPixelRatio\s*\(|WebGLRenderer|OffscreenCanvas")) return;
            var alt = new StringBuilder();
            foreach (string v in RatioNames(code)) { if (alt.Length > 0) alt.Append('|'); alt.Append(Regex.Escape(v)); }
            string N = @"(?<![\w$])(?:" + alt + @")(?![\w$])";
            // limited somewhere (Math.min(dpr, 2), dpr > 2 ? 2 : dpr, if (dpr > 2) dpr = 2, clamp(dpr, 1, 2)): nothing to say
            if (Regex.IsMatch(code, @"Math\s*\.\s*min\s*\([^;\n]*" + N + "|" + N + @"[^;\n]*Math\s*\.\s*min\s*\(")) return;
            if (Regex.IsMatch(code, N + @"\s*>=?\s*(\d+(?:\.\d+)?)\s*\?\s*\1(?![\d.])")) return;
            if (Regex.IsMatch(code, @"if\s*\(\s*" + N + @"\s*>=?\s*\d+(?:\.\d+)?\s*\)\s*\{?\s*" + N + @"\s*=(?!=)")) return;
            if (Regex.IsMatch(code, @"clamp\w*\s*\([^;\n]*" + N, IC)) return;
            var use = new List<int>();
            foreach (Match m in Regex.Matches(code, @"(?<!style\s*)\.\s*(?:width|height)\s*=(?!=)[^;\n]*?" + N)) use.Add(m.Index);
            foreach (Match m in Regex.Matches(code, @"\b(?:scale|setTransform|setPixelRatio)\s*\(\s*(?:window\s*\.\s*)?" + N)) use.Add(m.Index);
            if (use.Count == 0)
                foreach (Match m in Regex.Matches(code, @"\*\s*(?:(?:window|this)\s*\.\s*)?" + N + "|" + N + @"\s*\*")) use.Add(m.Index);
            use.Sort();
            foreach (int i in use) Hit(hits, "perf-canvas-dpr", MsgCanvas, p, i);
        }

        const string MsgCanvas = "This canvas is sized by devicePixelRatio with no upper limit. A page fills the screen in the slide show, so on a 4K display devicePixelRatio is 3 and every frame draws 9 times the pixels of the CSS size: use Math.min(devicePixelRatio || 1, 2) (1 to 1.5 is enough for glows, particles and soft gradients).";
        const string MsgBackdrop = "backdrop-filter: blur() blurs what lies behind the element again whenever that changes (scrolling, anything that moves under it), and at 4K the blur is 3 times as wide: use a nearly opaque background instead (rgba(..., .9)), or a still gradient that is drawn blurred.";
        const string MsgFilter = "A filter with blur() is animated here (@keyframes or a transition): the element is blurred anew on every frame, at 4K with a blur 3 times as wide. Animate opacity and transform instead (fade in a copy that is blurred once), or draw the soft shape with a radial-gradient.";
        const string MsgFollow = "This gradient is placed by a CSS variable that the script changes while the pointer moves: every move repaints the whole element. Draw the glow once in an element of its own and move that with transform: translate3d(x, y, 0).";
        const string MsgBlend = "mix-blend-mode makes the browser blend the element with everything behind it in an extra pass, again on every frame in which either of them changes: keep it to still elements over a still background, or write the blended colour directly.";
        const string MsgWeight = "@keyframes changes the weight of text (font-weight / font-variation-settings): the text is laid out and drawn again on every frame, and because the build embeds a font once per weight the page uses, the change shows in steps. Cross-fade two weights with opacity, or run it once and briefly.";
        static readonly string[] PerfOrder = { "perf-canvas-dpr", "perf-backdrop-filter", "perf-filter-anim", "perf-gradient-follow", "perf-blend", "perf-font-weight-anim", "perf-many-will-change" };

        // Pages of one deck usually share style sheets and scripts. A finding in such a file is reported with the first
        // page that has it and left out for the pages after it (they get one note instead). The key is rule + file +
        // lines; the value is the page that reported it first, so preparing the same page again repeats nothing away.
        // The list lives for one preparation pass: Invoke-ModernPrep / Invoke-PagePrep start a new one with PerfReset().
        static readonly Dictionary<string, string> PerfSeen = new Dictionary<string, string>();
        const string PerfSharedNote = " finding(s) in files shared with earlier pages are not repeated (see above): ";
        public static void PerfReset() { PerfSeen.Clear(); }

        // The findings of the performance rules for a page (PrepState from Begin), as issues with Where set.
        // sharedNote: the note about findings left out because an earlier page reported them (null when there are none).
        static List<Issue> PerfScan(PrepState st, out string sharedNote)
        {
            var issues = new List<Issue>();
            sharedNote = null;
            try
            {
                var allow = new HashSet<string>();
                foreach (Match m in Regex.Matches(st.Source ?? "", @"ppt-html-allow\s*:\s*([\w\s,-]+)", IC))
                    foreach (string id in m.Groups[1].Value.Split(new[] { ' ', ',', '\n', '\t' }, StringSplitOptions.RemoveEmptyEntries)) allow.Add(id.Trim().TrimEnd('-'));
                string mk;
                var parts = PerfParts(st, out mk);
                var hits = new List<PerfHit>();
                var wc = new List<KeyValuePair<PerfPart, int>>();
                var all = new StringBuilder();
                foreach (var p in parts) if (p.Js) all.Append(p.Soft).Append('\n');
                string js = all.ToString();
                bool moves = Regex.IsMatch(js, @"pointermove|mousemove") || Regex.IsMatch(mk, @"\son(?:pointer|mouse)move\s*=", IC);
                foreach (var p in parts)
                {
                    if (p.Js)
                    {
                        // el.style.backdropFilter = "blur(12px)": the assignment is found in the code, its value read from the text with strings
                        foreach (Match m in Regex.Matches(p.Scan, @"[bB]ackdropFilter\s*=(?!=)"))
                            if (Regex.IsMatch(p.Soft.Substring(m.Index, Math.Min(200, p.Soft.Length - m.Index)), @"^[bB]ackdropFilter\s*=\s*[""'`][^""'`\n]*blur\(\s*(?!0(?:px)?\s*\))")) Hit(hits, "perf-backdrop-filter", MsgBackdrop, p, m.Index);
                        foreach (Match m in Regex.Matches(p.Scan, @"\.\s*willChange\s*=(?!=)")) wc.Add(new KeyValuePair<PerfPart, int>(p, m.Index));
                        CanvasDpr(hits, p);
                        continue;
                    }
                    string css = p.Scan;
                    var kf = KeyframeRanges(css);
                    foreach (Match m in Regex.Matches(css, @"(?<![\w-])(?:-webkit-)?backdrop-filter\s*:[^;{}]*\bblur\s*\(\s*(?!0(?:px)?\s*\))", IC)) Hit(hits, "perf-backdrop-filter", MsgBackdrop, p, m.Index);
                    foreach (Match m in Regex.Matches(css, @"(?<![\w-])mix-blend-mode\s*:\s*(?!normal\b|initial\b|inherit\b|unset\b|revert\b)[a-z]", IC)) Hit(hits, "perf-blend", MsgBlend, p, m.Index);
                    foreach (Match m in Regex.Matches(css, @"(?<![\w-])(?:font-variation-settings|font-weight)\s*:", IC)) if (InRanges(kf, m.Index)) Hit(hits, "perf-font-weight-anim", MsgWeight, p, m.Index);
                    foreach (Match m in Regex.Matches(css, @"(?<![\w-])will-change\s*:\s*(?!auto\b)[a-z-]", IC)) wc.Add(new KeyValuePair<PerfPart, int>(p, m.Index));
                    // a filter with blur() inside @keyframes, or in a rule (or a rule for the same element) that has a transition of filter
                    MatchCollection blurs = BlurFilterRx.Matches(css);
                    foreach (Match m in blurs) if (InRanges(kf, m.Index)) Hit(hits, "perf-filter-anim", MsgFilter, p, m.Index);
                    foreach (Match m in Regex.Matches(css, @"(?<![\w-])transition(?:-property)?\s*:[^;{}]*(?<![\w-])filter\b", IC))
                    {
                        string[] rule = RuleAround(css, m.Index);
                        bool found = BlurFilterRx.IsMatch(rule[1]);
                        var mine = SelTokens(rule[0]);
                        if (!found && mine.Count > 0)
                            foreach (Match b in blurs)
                            {
                                if (InRanges(kf, b.Index)) continue;
                                foreach (string t in SelTokens(RuleAround(css, b.Index)[0])) if (mine.Contains(t)) { found = true; break; }
                                if (found) break;
                            }
                        if (found) Hit(hits, "perf-filter-anim", MsgFilter, p, m.Index);
                    }
                    // a gradient whose position is a CSS variable that a script of the page writes, in a page that listens to pointer moves
                    if (moves)
                        foreach (Match m in Regex.Matches(css, @"(?:radial|conic)-gradient\(\s*[^;{}]*?\bat\s+([^,;{}]*)", IC))
                            foreach (Match v in Regex.Matches(m.Groups[1].Value, @"var\(\s*(--[\w-]+)"))
                                if (Regex.IsMatch(js, Regex.Escape(v.Groups[1].Value) + @"(?![\w-])")) { Hit(hits, "perf-gradient-follow", MsgFollow, p, m.Index); break; }
                }
                if (wc.Count > 8)
                    foreach (var x in wc)
                        Hit(hits, "perf-many-will-change", "will-change is set in " + wc.Count + " places. Every element it applies to keeps a layer of its own in video memory (one full-screen layer at 4K is about 33 MB), and many layers make every frame slower: keep it on the few small elements that really move.", x.Key, x.Value);
                foreach (string id in PerfOrder)
                    foreach (var h in hits)
                    {
                        if (h.Id != id || allow.Contains(id)) continue;
                        var sb = new StringBuilder();
                        for (int k = 0; k < h.Lines.Count && k < 8; k++) { if (k > 0) sb.Append(", "); sb.Append(h.Lines[k]); }
                        if (h.Lines.Count > 8) sb.Append(", ... (" + h.Lines.Count + " lines)");
                        issues.Add(new Issue { Severity = "warn", Rule = id, Message = h.Msg + PerfDoc, Snippet = h.Snippet, Line = h.Lines[0], Lines = sb.ToString(), Count = h.Count,
                            Where = (h.File.Length > 0 ? h.File + " line " : "source line ") + sb.ToString(), File = h.Full ?? "" });
                    }
                // findings in linked files that an earlier page of this pass has reported already are not repeated
                string owner = st.BaseDir + "|" + (st.Source ?? "").Length + "|" + (st.Source ?? "").GetHashCode();
                var kept = new List<Issue>();
                var names = new List<string>();
                int skipped = 0;
                foreach (var i in issues)
                {
                    if (i.File.Length == 0) { kept.Add(i); continue; }
                    string key = i.Rule + "|" + i.File.ToLowerInvariant() + "|" + i.Lines;
                    string first;
                    if (PerfSeen.TryGetValue(key, out first))
                    {
                        if (first != owner)
                        {
                            skipped++;
                            string n = Path.GetFileName(i.File);
                            if (!names.Contains(n)) names.Add(n);
                            continue;
                        }
                    }
                    else PerfSeen[key] = owner;
                    kept.Add(i);
                }
                if (skipped > 0) sharedNote = skipped + PerfSharedNote + string.Join(", ", names.ToArray());
                issues = kept;
            }
            catch { }   // an unusual page must never stop a build over a hint
            return issues;
        }

        static string[] PerfLines(PrepState st, out string sharedNote)
        {
            var lines = new List<string>();
            foreach (var i in PerfScan(st, out sharedNote))
            {
                lines.Add("    warn  [" + i.Rule + "] " + i.Where + ": " + i.Message);
                if (!string.IsNullOrEmpty(i.Snippet)) lines.Add("          > " + i.Snippet);
            }
            return lines.ToArray();
        }

        // The same findings as report lines ("    warn  [rule] source line N: ..." and the line of the page under it),
        // followed by the note about findings in shared files that are not repeated, when there is one.
        public static string[] PerfLines(PrepState st)
        {
            string shared;
            var lines = new List<string>(PerfLines(st, out shared));
            if (shared != null) lines.Add("    note: " + shared);
            return lines.ToArray();
        }

        // ------------------------------------------------------------------ helpers for the callers

        public static string XmlEscape(string s)
        {
            var sb = new StringBuilder(s.Length + s.Length / 8);
            foreach (char c in s)
            {
                if (c == '<') sb.Append("&lt;");
                else if (c == '>') sb.Append("&gt;");
                else if (c == '&') sb.Append("&amp;");
                else if (c == '\r') { }
                else if (c < 0x20 && c != '\n' && c != '\t') { }
                else sb.Append(c);
            }
            return sb.ToString();
        }

        // Text for a <script> string literal (JSON style), safe inside HTML.
        public static string JsString(string s)
        {
            var sb = new StringBuilder(s.Length + 64);
            sb.Append('"');
            foreach (char c in s)
            {
                switch (c)
                {
                    case '\\': sb.Append("\\\\"); break;
                    case '"': sb.Append("\\\""); break;
                    case '\n': sb.Append("\\n"); break;
                    case '\r': break;
                    case '\t': sb.Append("\\t"); break;
                    case '<': sb.Append("\\u003C"); break;
                    case '>': sb.Append("\\u003E"); break;
                    case '&': sb.Append("\\u0026"); break;
                    case (char)0x2028: sb.Append("\\u2028"); break;
                    case (char)0x2029: sb.Append("\\u2029"); break;
                    default: if (c < 0x20) sb.Append("\\u" + ((int)c).ToString("X4")); else sb.Append(c); break;
                }
            }
            sb.Append('"');
            return sb.ToString();
        }

        public static void WriteUtf16(string path, string text)
        {
            using (var fs = new FileStream(path, FileMode.Create, FileAccess.Write))
            {
                fs.WriteByte(0xFF); fs.WriteByte(0xFE);
                byte[] b = Encoding.Unicode.GetBytes(text);
                fs.Write(b, 0, b.Length);
            }
        }
    }
}

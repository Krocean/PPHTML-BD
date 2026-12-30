/* A page with more letters than PowerPoint for Mac takes in a block (5 x 1024 x 1024) comes compressed, with 15 bits in each
   letter (scripts/block.py). It goes where PowerPoint puts a page, and its scripts run behind it, one after another, as there. */
(async (text, size) => {
  const bytes = new Uint8Array(size), box = document.getElementById("container") || document.body;
  for (let i = 0, k = 0, n = 0, bits = 0; i < text.length; i++) {
    const c = text.charCodeAt(i);
    bits = bits << 15 | c - (c < 0xAC00 ? 0x3400 : 0x3C00);
    for (n += 15; n > 7;) bytes[k++] = bits >> (n -= 8);
  }
  const page = await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate"))).text(), lid = box.querySelectorAll("[data-pphtml-lid]");
  box.innerHTML = page;
  box.prepend(...lid);
  for (const old of box.querySelectorAll("script")) { document.body.append(Object.assign(document.createElement("script"), { text: old.text })); old.remove(); }
})(__PAGE__);

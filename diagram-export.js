// Work on a snapshot so the displayed SVG and its responsive sizing stay intact.
async function diagramFile(svg, format) {
  const copy = svg.cloneNode(true);
  const {width, height} = copy.viewBox.baseVal;
  if (!(width > 0 && height > 0)) throw new Error("Missing diagram dimensions");

  function serialize(scale, unit) {
    copy.setAttribute("width", (width * scale).toFixed(3) + unit);
    copy.setAttribute("height", (height * scale).toFixed(3) + unit);
    return new Blob([new XMLSerializer().serializeToString(copy)], {type:"image/svg+xml;charset=utf-8"});
  }
  // Give Word a physical size within a portrait page, preserving the viewBox.
  if (format === "svg") return serialize(Math.min(155 / width, 225 / height), "mm");

  // Render the sheet itself, independent of the preview pane and display density.
  const scale = 3508 / Math.max(width, height);
  const canvas = document.createElement("canvas");
  canvas.width = Math.max(1, Math.round(width * scale));
  canvas.height = Math.max(1, Math.round(height * scale));
  const image = new Image();
  const url = URL.createObjectURL(serialize(scale, "px"));
  try {
    image.src = url;
    await image.decode();
    canvas.getContext("2d").drawImage(image, 0, 0, canvas.width, canvas.height);
  } finally {
    URL.revokeObjectURL(url);
  }
  const png = await new Promise(resolve => canvas.toBlob(resolve, "image/png"));
  if (!png) throw new Error("PNG encoding failed");
  if (format === "png") return png;
  if (format !== "pdf") throw new Error("Unknown export format");

  // Load the PDF writer only on demand. No model or image is uploaded.
  if (!window.PDFLib) {
    await new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = "https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/dist/pdf-lib.min.js";
      script.integrity = "sha384-weMABwrltA6jWR8DDe9Jp5blk+tZQh7ugpCsF3JwSA53WZM9/14PjS5LAJNHNjAI";
      script.crossOrigin = "anonymous";
      script.onload = resolve;
      script.onerror = () => reject(new Error("Cannot load pdf-lib"));
      document.head.appendChild(script);
    });
  }
  const pdf = await PDFLib.PDFDocument.create();
  const bitmap = await pdf.embedPng(await png.arrayBuffer());
  const size = [...PDFLib.PageSizes.A4];
  if (width > height) size.reverse();
  const page = pdf.addPage(size);
  const margin = 10 * 72 / 25.4;
  const fit = bitmap.scaleToFit(page.getWidth() - 2 * margin, page.getHeight() - 2 * margin);
  page.drawImage(bitmap, {
    x:(page.getWidth() - fit.width) / 2, y:(page.getHeight() - fit.height) / 2,
    width:fit.width, height:fit.height
  });
  return new Blob([await pdf.save()], {type:"application/pdf"});
}

function saveFile(file, name) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(file);
  link.download = name;
  document.body.appendChild(link);
  link.click();
  link.remove();
  // Allow the browser to start reading the URL before releasing it.
  setTimeout(() => URL.revokeObjectURL(link.href), 60_000);
}

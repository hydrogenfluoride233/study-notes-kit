// 表格收窄：像 Word 的「根据内容调整表格」。
// 1. 关掉「折行等长」，按浏览器原本分的列宽，量每列最长的一行：每格行数与不收窄时相同。
// 2. 余下的版心宽度依次让给最容易整列排回一行的列。
// 3. 开回「折行等长」，按上面的列宽排好后，再把每列收到匀开后最长那行的宽度，去掉格内空白。
// 表格整体随之变窄、居中。只在版式开了 fit_tables 时注入；在 beforeprint 里跑，此时已是打印排版宽度。
(function () {
  function lineWidth(span, pad) {
    let w = 0;
    for (const rc of span.getClientRects()) w = Math.max(w, rc.width);
    return Math.ceil(w + pad) + 2;
  }

  function setWidths(table, width) {
    let cg = table.querySelector(":scope > colgroup.fit");
    if (!cg) {
      cg = document.createElement("colgroup");
      cg.className = "fit";
      table.insertBefore(cg, table.firstChild);
    }
    cg.innerHTML = "";
    for (const w of width) {
      const c = document.createElement("col");
      c.style.width = w + "px";
      cg.appendChild(c);
    }
    table.style.tableLayout = "fixed";
    table.style.width = width.reduce((a, b) => a + b, 0) + "px";
  }

  function measure(cells, ncol, prop, value) {
    const w = new Array(ncol).fill(0);
    for (const c of cells) c.span.style[prop] = value;
    for (const c of cells) w[c.i] = Math.max(w[c.i], lineWidth(c.span, c.pad));
    for (const c of cells) c.span.style[prop] = "";
    return w;
  }

  function fit(table) {
    const rows = Array.from(table.rows);
    if (!rows.length) return;
    const avail = Math.ceil(table.parentElement.clientWidth) || Math.ceil(table.getBoundingClientRect().width);
    const ncol = Math.max(...rows.map(r => r.cells.length));
    const cells = [];
    for (const r of rows) {
      Array.from(r.cells).forEach((cell, i) => {
        if (cell.colSpan > 1) return;
        const span = document.createElement("span");
        span.className = "fitc";
        while (cell.firstChild) span.appendChild(cell.firstChild);
        cell.appendChild(span);
        const cs = getComputedStyle(cell);
        cells.push({ cell, span, i, pad: parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight) });
      });
    }
    // 1. 原列宽下的普通折行
    for (const c of cells) c.cell.style.textWrapStyle = "auto";
    const greedy = measure(cells, ncol, "whiteSpace", "");
    const wide = measure(cells, ncol, "whiteSpace", "nowrap");
    // 2. 余量让给最容易排回一行的列
    let width;
    if (wide.reduce((a, b) => a + b, 0) <= avail) {
      width = wide;
    } else {
      width = greedy.slice();
      let spare = avail - width.reduce((a, b) => a + b, 0);
      const order = width.map((_, i) => i).sort((a, b) => (wide[a] - width[a]) - (wide[b] - width[b]));
      for (const i of order) {
        const gap = wide[i] - width[i];
        if (gap > 0 && gap <= spare) { width[i] = wide[i]; spare -= gap; }
      }
    }
    setWidths(table, width);
    // 3. 开回折行等长，收掉格内空白
    for (const c of cells) c.cell.style.textWrapStyle = "";
    const balanced = measure(cells, ncol, "whiteSpace", "");
    setWidths(table, width.map((w, i) => Math.min(w, balanced[i])));
  }

  let done = false;
  window.addEventListener("beforeprint", function () {
    if (done) return;
    done = true;
    document.querySelectorAll("table").forEach(fit);
  });
})();

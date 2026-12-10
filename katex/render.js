// stdin: JSON [{tex, display}] -> stdout: JSON [html]
// cwd 是 KaTeX 安装目录（含 node_modules/katex）；加 --mhchem 载入化学式扩展与 \eq 宏。
const path = require('path');
const root = process.cwd();
const katex = require(path.join(root, 'node_modules/katex'));
const mhchem = process.argv.includes('--mhchem');
if (mhchem) require(path.join(root, 'node_modules/katex/dist/contrib/mhchem.js'));
const macros = {'\\eq': '\\xlongequal{\\text{#1}}'};

let buf = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', d => buf += d);
process.stdin.on('end', () => {
  const out = JSON.parse(buf).map(({tex, display}) => {
    try {
      return katex.renderToString(tex, {displayMode: display, throwOnError: true, strict: 'ignore', macros});
    } catch (e) {
      return `<span style="color:#c00">[公式错误: ${e.message.replace(/</g, '&lt;')}]</span>`;
    }
  });
  process.stdout.write(JSON.stringify(out));
});

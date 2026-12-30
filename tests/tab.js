// Renders the tab once with a stubbed Hermes SDK; reads the /summary body on stdin, prints each box's rows as JSON.
const fs = require("fs");
const summary = JSON.parse(fs.readFileSync(0, "utf8"));
const h = (type, props, ...children) => (typeof type === "function" ? type({ ...props, children }) : { type, props, children });
const box = ({ children }) => ({ children });
let page, states = 0;
global.window = {
  __HERMES_PLUGIN_SDK__: {
    React: { createElement: h },
    hooks: { useState: () => [states++ === 0 ? summary : null, () => {}], useEffect: () => {} },
    components: { Card: box, CardHeader: box, CardTitle: box, CardContent: box, Badge: box },
  },
  __HERMES_PLUGINS__: { register: (_, p) => (page = p) },
};
require("../dashboard/dist/index.js");
const cells = [];
const walk = (n) => {
  if (Array.isArray(n)) return n.forEach(walk);
  if (!n || typeof n !== "object") return;
  if (n.type === "dt" || n.type === "dd") cells.push(n.children.flat().join(""));
  walk(n.children);
};
walk(page());
console.log(JSON.stringify(Object.fromEntries(cells.flatMap((c, i) => (i % 2 ? [] : [[c, cells[i + 1]]])))));

/*
 * Parity check: the browser classifier must agree with the Python tool.
 * Run from the project root:  node scripts/check_parity.js
 * Checks (1) each example key: same family and same four features as
 * classify_key.py, and (2) every row of data/dataset.csv: the generated
 * browser rules give the same family as the trained Python tree.
 */
const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const root = path.join(__dirname, "..");

global.classifyTree = new Function(
  fs.readFileSync(path.join(root, "docs", "tree_rules.js"), "utf8") + "; return classifyTree;"
)();
const KC = require(path.join(root, "docs", "classifier.js"));

let failures = 0;
const examples = fs.readdirSync(path.join(root, "examples")).filter(f => f.endsWith(".pem")).sort();
for (const file of examples) {
  const pem = fs.readFileSync(path.join(root, "examples", file), "utf8");
  const js = KC.classifyKey(pem);
  const py = execFileSync("python3", ["classify_key.py", path.join("examples", file)], { cwd: root }).toString();
  const pyFamily = /Predicted family: (\S+)/.exec(py)[1];
  const pyFeat = {};
  for (const m of py.matchAll(/^\s+(\w+): ([\d,]+) bytes$/gm)) pyFeat[m[1]] = Number(m[2].replace(/,/g, ""));
  const same = pyFamily === js.family &&
    Object.keys(pyFeat).every(k => pyFeat[k] === js.features[k]);
  if (!same) failures++;
  console.log(`${same ? "OK  " : "FAIL"} ${file}: JS=${js.family} Python=${pyFamily}`);
}

const lines = fs.readFileSync(path.join(root, "data", "dataset.csv"), "utf8").trim().split("\n");
const header = lines.shift().split(",");
const idx = name => header.indexOf(name);
let rowsChecked = 0, rowMismatch = 0;
for (const line of lines) {
  const c = line.split(",");
  const f = {
    total_len: Number(c[idx("total_len")]), oid_len: Number(c[idx("oid_len")]),
    params_len: Number(c[idx("params_len")]), bitstring_len: Number(c[idx("bitstring_len")])
  };
  const fam = global.classifyTree(f).family;
  rowsChecked++;
  if (fam !== c[idx("family")]) rowMismatch++;
}
console.log(`Dataset rows checked: ${rowsChecked.toLocaleString("en-US")}, label mismatches: ${rowMismatch}`);
if (rowMismatch) failures++;
if (failures) { console.log("PARITY CHECK FAILED"); process.exit(1); }
console.log("PARITY CHECK PASSED");

const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '../docs/walk');
const file = name => path.join(root, name);
const text = name => fs.readFileSync(file('assets/' + name + '.json'), 'utf8');
const bytes = name => fs.readFileSync(file('assets/' + name + '.bin'));
function image(name, inline) {
  if (!inline) return name;
  const format = name.endsWith('.webp') ? 'webp' : 'jpeg';
  return 'data:image/' + format + ';base64,' + fs.readFileSync(file(name)).toString('base64');
}
function materials(inline) {
  const entries = Object.entries(JSON.parse(text('maps')));
  return Object.fromEntries(entries.map(([key, name]) => [key, image(name, inline)]));
}
module.exports = {root, text, bytes, image, materials};

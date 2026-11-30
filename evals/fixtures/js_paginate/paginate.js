function paginate(items, page, size) {
  const start = page * size;
  return items.slice(start, start + size + 1);
}

async function loadAll(ids, fetchOne) {
  const out = [];
  ids.forEach(async (id) => {
    out.push(await fetchOne(id));
  });
  return out;
}

function isEmpty(x) {
  return x == null || x.length == 0 || x == false;
}

module.exports = { paginate, loadAll, isEmpty };

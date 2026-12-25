// OMEP Dictionary | Carl B. Brock, BrockStar Media Corp.
export const PIN =
  "852bd5ca7e32d57d0f41b3f51d25cb7ec06794ab02c5c54fdadce36ddf1df3cb";
export function createTranslator(index, packs) {
  const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
  const isObject = (o) =>
    o !== null && typeof o === "object" && !Array.isArray(o);
  const exact = (o, cols) =>
    isObject(o) &&
    Object.keys(o).length === cols.length &&
    cols.every((c) => has(o, c));
  const norm = (s) => s.normalize("NFC").trim().replace(/\s+/gu, " ");
  const copy = (x) => JSON.parse(JSON.stringify(x));
  const en = packs.en,
    languages = Object.freeze(Object.keys(index.sha256));
  const lookups = new Map();
  const flags = { reviewRequired: true, allowAutomaticUse: false };
  const hold = (reason) => ({
    status: "hold",
    reason,
    ...flags,
    text: null,
    lines: [],
    boxes: null,
  });
  function prefix(l, q) {
    return q === null
      ? ""
      : packs[l].qualifiers[q].label + (["zh", "ja"].includes(l) ? "：" : ": ");
  }
  const display = (l, k, q) => prefix(l, q) + packs[l].terms[k].label;
  function lookup(l) {
    if (!languages.includes(l)) throw Error("Unknown language");
    if (lookups.has(l)) return lookups.get(l);
    const p = packs[l],
      map = new Map();
    if (
      p.language !== l ||
      p.profile !== index.profile ||
      p.masterVersion !== index.version ||
      p.role !== (l === "en" ? "master" : "overlay") ||
      p.review !== "unreviewed" ||
      (l !== "en" && p.masterSha256 !== index.sha256.en)
    )
      throw Error("Master mismatch");
    for (const group of ["terms", "qualifiers"]) {
      if (!exact(p[group], Object.keys(en[group])))
        throw Error("Incomplete pack");
      for (const [key, t] of Object.entries(p[group])) {
        if (
          t.english !== en[group][key].label ||
          t.definition !== en[group][key].definition
        )
          throw Error("Reference mismatch");
      }
    }
    for (const [k, v] of Object.entries(en.terms)) {
      for (const q of [null, ...v.allowed]) {
        for (const word of [p.terms[k].label, ...p.terms[k].aliases]) {
          const name = norm(prefix(l, q) + word),
            old = map.get(name);
          if (!name || (old && (old[0] !== k || old[1] !== q)))
            throw Error("Ambiguous expression");
          map.set(name, [k, q]);
        }
      }
    }
    lookups.set(l, map);
    return map;
  }
  function catalog(language = "en") {
    lookup(language);
    return copy(packs[language]);
  }
  function about(language = "en") {
    lookup(language);
    const p = packs[language];
    return {
      ...p.about,
      language,
      role: p.role,
      version: p.version,
      masterVersion: p.masterVersion,
      review: p.review,
    };
  }
  function translate(request, target = null, source = "en") {
    if (typeof request === "string")
      request = { source, target, items: [{ id: "1", text: request }] };
    else if (target !== null || source !== "en") return hold("invalid_request");
    if (!exact(request, ["source", "target", "items"]))
      return hold("invalid_request");
    const { source: src, target: dst, items } = request;
    if (!languages.includes(src) || !languages.includes(dst))
      return hold("unsupported_language");
    if (!Array.isArray(items) || items.length < 1 || items.length > 64)
      return hold("invalid_items");
    const table = lookup(src);
    lookup(dst);
    lookup("en");
    const boxes = Object.fromEntries(
      Array.from({ length: 10 }, (_, i) => ["T" + (i + 1), []]),
    );
    const lines = [],
      seen = new Set();
    function emit(tag, owner, field, values) {
      const ref = tag + "." + (boxes[tag].length + 1);
      boxes[tag].push({ ref, owner, field, ...values });
      boxes.T10.push({
        claim: ref,
        owner,
        field,
        method: "controlled_lookup",
        verification: "unreviewed",
        source: src,
        target: dst,
        sourceRelease: packs[src].version,
        targetRelease: packs[dst].version,
        masterRelease: en.version,
        masterSha256: index.sha256.en,
      });
      return ref;
    }
    for (const x of items) {
      if (
        !isObject(x) ||
        typeof x.id !== "string" ||
        !/^[a-zA-Z0-9_-]{1,48}$/u.test(x.id) ||
        seen.has(x.id)
      )
        return hold("invalid_owner");
      seen.add(x.id);
      let match;
      if (
        exact(x, ["id", "text"]) &&
        typeof x.text === "string" &&
        [...x.text].length <= 512 &&
        !/[\n\r]/.test(x.text)
      )
        match = table.get(norm(x.text));
      else if (
        exact(x, ["id", "concept"]) ||
        exact(x, ["id", "concept", "qualifier"])
      ) {
        const q = has(x, "qualifier") ? x.qualifier : null;
        if (
          typeof x.concept === "string" &&
          has(en.terms, x.concept) &&
          (q === null || en.terms[x.concept].allowed.includes(q))
        )
          match = [x.concept, q];
      }
      if (!match) return hold("unsupported_expression");
      const [k, q] = match,
        control = en.terms[k],
        field = has(x, "text") ? "text" : "concept";
      const ref = emit(control.category, x.id, field, { concept: k });
      if (q !== null)
        emit("T9", x.id, field === "text" ? "text" : "qualifier", {
          subjectRef: ref,
          predicate: "qualified_by",
          value: q,
        });
      lines.push({
        id: x.id,
        concept: k,
        qualifier: q,
        sourceText: field === "text" ? x.text : display(src, k, q),
        translation: display(dst, k, q),
        englishControl: {
          text: display("en", k, q),
          definition: control.definition,
          qualification: q ? en.qualifiers[q].definition : null,
        },
      });
    }
    return {
      profile: index.profile,
      version: index.version,
      source: src,
      target: dst,
      status: "needs_review",
      ...flags,
      text: lines.map((x) => x.translation).join("\n"),
      lines,
      boxes,
    };
  }
  function verify(request, proposed) {
    const a = translate(request);
    if (a.status === "hold") return a;
    if (
      !Array.isArray(proposed) ||
      proposed.some((x) => !exact(x, ["id", "text"]))
    )
      return hold("invalid_candidate");
    const b = translate({ source: a.target, target: "en", items: proposed });
    if (b.status === "hold") return b;
    const m = new Map(b.lines.map((x) => [x.id, x]));
    if (
      m.size !== a.lines.length ||
      a.lines.some(
        (x) =>
          m.get(x.id)?.concept !== x.concept ||
          m.get(x.id)?.qualifier !== x.qualifier,
      )
    )
      return hold("meaning_or_owner_changed");
    return { status: "matched_for_review", ...flags };
  }
  const links = {
    located_at: "T3/T1",
    uses_device: "T4/T6",
    care_setting: "T4/T7",
    involves_substance: "T4/T5",
    observed_in: "T3/T8",
  };
  const token = (t) => typeof t === "string" && /^[a-zA-Z0-9_-]{1,48}$/.test(t);
  function express(record) {
    if (!exact(record, ["origin", "items", "links"]))
      return hold("invalid_record");
    const { origin, items } = record;
    if (
      !exact(origin, ["source", "release", "id"]) ||
      !Object.values(origin).every(token)
    )
      return hold("invalid_origin");
    if (
      !Array.isArray(items) ||
      items.length < 1 ||
      items.length > 64 ||
      !Array.isArray(record.links) ||
      record.links.length > 128
    )
      return hold("invalid_record");
    const boxes = Object.fromEntries(
      Array.from({ length: 10 }, (_, i) => ["T" + (i + 1), []]),
    );
    const refs = new Map(),
      seen = new Set();
    function emit(tag, owner, field, values) {
      const ref = tag + "." + (boxes[tag].length + 1);
      boxes[tag].push({ ref, owner, field, ...values });
      boxes.T10.push({
        claim: ref,
        owner,
        field,
        origin: { ...origin },
        method: "declared",
        verification: "unreviewed",
        masterRelease: en.version,
        masterSha256: index.sha256.en,
      });
      return ref;
    }
    for (const [n, item] of items.entries()) {
      if (!isObject(item) || has(item, "text")) return hold("invalid_item");
      const { id, concept } = item;
      if (!token(id) || refs.has(id)) return hold("invalid_owner");
      const q = has(item, "qualifier") ? item.qualifier : null;
      if (
        !(
          exact(item, ["id", "concept"]) ||
          exact(item, ["id", "concept", "qualifier"])
        ) ||
        typeof concept !== "string" ||
        !has(en.terms, concept) ||
        (q !== null && !en.terms[concept].allowed.includes(q))
      )
        return hold("unsupported_expression");
      const ref = emit(
        en.terms[concept].category,
        id,
        "/items/" + n + "/concept",
        { concept },
      );
      refs.set(id, ref);
      if (q !== null)
        emit("T9", id, "/items/" + n + "/qualifier", {
          subjectRef: ref,
          predicate: "qualified_by",
          value: q,
        });
    }
    for (const [n, l] of record.links.entries()) {
      if (
        !exact(l, ["subject", "predicate", "target"]) ||
        !Object.values(l).every(token)
      )
        return hold("invalid_link");
      const { subject: a, predicate: r, target: b } = l;
      const key = [a, r, b].join("/"),
        s = refs.get(a),
        t = refs.get(b);
      if (
        !s ||
        !t ||
        !has(links, r) ||
        links[r] !== s.split(".")[0] + "/" + t.split(".")[0] ||
        seen.has(key)
      )
        return hold("invalid_link");
      seen.add(key);
      emit("T9", a, "/links/" + n, {
        subjectRef: s,
        predicate: r,
        targetRef: t,
      });
    }
    return {
      profile: index.profile,
      kind: "expression",
      record: copy(record),
      boxes,
      status: "needs_review",
      ...flags,
    };
  }
  function equal(a, b) {
    if (a === b) return true;
    if (Array.isArray(a))
      return (
        Array.isArray(b) &&
        a.length === b.length &&
        a.every((x, i) => equal(x, b[i]))
      );
    if (!isObject(a) || !exact(b, Object.keys(a))) return false;
    return Object.keys(a).every((k) => equal(a[k], b[k]));
  }
  function consistent(p) {
    if (!isObject(p) || p.kind !== "expression") return false;
    const original = express(p.record);
    return original.status !== "hold" && equal(original, p);
  }
  function checkExpression(trusted, candidate) {
    if (!consistent(trusted) || !consistent(candidate))
      return hold("invalid_packet");
    if (!equal(trusted, candidate)) return hold("expression_changed");
    return { status: "matched_for_review", ...flags };
  }
  function render(packet, language) {
    if (!consistent(packet)) return hold("invalid_packet");
    const r = translate({
      source: "en",
      target: language,
      items: packet.record.items,
    });
    if (r.status === "hold") return r;
    return {
      status: "needs_review",
      ...flags,
      language,
      expression: copy(packet),
      lines: r.lines,
      labelEvidence: r.boxes.T10,
    };
  }
  return Object.freeze({
    express,
    render,
    checkExpression,
    catalog,
    about,
    translate,
    verify,
    languages,
  });
}

import {
  translate,
  verify,
  type Request,
} from "@brockstar3540/omep-dictionary";
const req: Request = {
  source: "en",
  target: "ar",
  items: [{ id: "symptom", text: "headache" }],
};
const result = translate(req);
if (result.status === "needs_review") {
  const labels = result.lines.map(({ id, translation }) => ({
    id,
    text: translation,
  }));
  console.log(verify(req, labels).status);
}
import {
  express,
  render,
  checkExpression,
} from "@brockstar3540/omep-dictionary";
const packet = express({
  origin: { source: "demo", release: "1", id: "sample" },
  items: [
    { id: "s", concept: "pain", qualifier: "reported" },
    { id: "a", concept: "knee", qualifier: "left" },
  ],
  links: [{ subject: "s", predicate: "located_at", target: "a" }],
});
if (packet.status === "needs_review") {
  const view = render(packet, "es");
  if (view.status === "needs_review")
    console.log(checkExpression(packet, view.expression).status);
}

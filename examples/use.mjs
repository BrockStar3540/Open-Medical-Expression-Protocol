import { translate, verify } from "@brockstar3540/omep-dictionary";
const request = {
  source: "en",
  target: "es",
  items: [{ id: "a", text: "headache" }],
};
const result = translate(request);
if (result.status === "hold") console.log("Review the original", result.reason);
else {
  for (const line of result.lines)
    console.log(line.translation, "\n", line.englishControl.definition);
  console.log(verify(request, [{ id: "a", text: "dolor de cabeza" }]).status);
}

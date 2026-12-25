export type Owner = string;
export type TextItem = { id: Owner; text: string };
export type ConceptItem = {
  id: Owner;
  concept: string;
  qualifier?: string | null;
};
export type Request = {
  source: string;
  target: string;
  items: (TextItem | ConceptItem)[];
};
type Safety = { reviewRequired: true; allowAutomaticUse: false };
type Hold = Safety & {
  status: "hold";
  reason: string;
  text: null;
  boxes: null;
  lines: [];
};
type Line = {
  id: Owner;
  concept: string;
  qualifier: string | null;
  sourceText: string;
  translation: string;
  englishControl: {
    text: string;
    definition: string;
    qualification: string | null;
  };
};
export type Result =
  | Hold
  | (Safety & {
      status: "needs_review";
      profile: "omep/ten-1";
      source: string;
      target: string;
      version: string;
      text: string;
      lines: Line[];
      boxes: Record<string, Record<string, string>[]>;
    });
type About = {
  credit: string;
  website: string;
  github: string;
  message: string;
  project: string;
  plugin: string;
  architecture: string;
};
type Entry = { label: string; english: string; definition: string };
export type Pack = {
  profile: string;
  role: "master" | "overlay";
  language: string;
  name: string;
  version: string;
  about: About;
  review: "unreviewed";
  categories: Record<string, string>;
  terms: Record<
    string,
    Entry & { aliases: string[]; category?: string; allowed?: string[] }
  >;
  qualifiers: Record<string, Entry>;
};
export function translate(
  input: string,
  target: string,
  source?: string,
): Result;
export function translate(input: Request): Result;
export function catalog(language?: string): Pack;
export function about(language?: string): About &
  Pick<Pack, "language" | "role" | "version" | "review"> & {
    masterVersion: string;
  };
export function verify(
  input: Request,
  proposed: TextItem[],
): Hold | (Safety & { status: "matched_for_review" });
export const languages: readonly string[];
export type ExpressionInput = {
  origin: { source: string; release: string; id: string };
  items: ConceptItem[];
  links: {
    subject: string;
    predicate:
      | "located_at"
      | "uses_device"
      | "care_setting"
      | "involves_substance"
      | "observed_in";
    target: string;
  }[];
};
export type Expression = Safety & {
  status: "needs_review";
  kind: "expression";
  profile: "omep/ten-1";
  record: ExpressionInput;
  boxes: Record<string, Record<string, unknown>[]>;
};
export function express(record: ExpressionInput): Expression | Hold;
export function checkExpression(
  trusted: Expression,
  candidate: Expression,
): Hold | (Safety & { status: "matched_for_review" });
export function render(
  packet: Expression,
  language: string,
):
  | Hold
  | (Safety & {
      status: "needs_review";
      language: string;
      expression: Expression;
      lines: Line[];
      labelEvidence: Record<string, string>[];
    });

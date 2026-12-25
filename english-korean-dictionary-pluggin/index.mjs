import { translate, about } from "../js/index.mjs";
const language = "ko";
export const fromEnglish = text => translate(text, language, "en");
export const toEnglish = text => translate(text, "en", language);
export const metadata = () => about(language);

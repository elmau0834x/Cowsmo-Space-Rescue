import { cloneElement, isValidElement } from "react";
import type { ReactNode } from "react";
import { useAppLanguage } from "../context/AuthContext";
import { translate } from "../lib/i18n";

const translatableAttributes = new Set(["alt", "aria-label", "description", "eyebrow", "label", "placeholder", "text", "title"]);

function localize(node: ReactNode, language: "es" | "en"): ReactNode {
  if (typeof node === "string") {
    const text = node.trim();
    if (!text) return node;
    const leading = node.slice(0, node.indexOf(text));
    const trailing = node.slice(node.indexOf(text) + text.length);
    return `${leading}${translate(text, language)}${trailing}`;
  }
  if (Array.isArray(node)) {
    return node.map((child, index) => {
      const localized = localize(child, language);
      return isValidElement(localized) && localized.key === null
        ? cloneElement(localized, { key: index })
        : localized;
    });
  }
  if (!isValidElement(node)) return node;

  const props: Record<string, unknown> = { ...node.props };
  if (props["data-no-translate"]) return node;
  if (props.children !== undefined) props.children = localize(props.children as ReactNode, language);
  for (const attribute of translatableAttributes) {
    if (typeof props[attribute] === "string") {
      props[attribute] = translate(props[attribute] as string, language);
    }
  }
  return cloneElement(node, props);
}

export function TranslateTree({ children }: { children: ReactNode }) {
  const language = useAppLanguage();
  return <>{localize(children, language)}</>;
}

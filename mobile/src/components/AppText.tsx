import type { PropsWithChildren } from "react";
import { Text, type TextProps } from "react-native";

import { colors, type as typography } from "../theme/tokens";

type Variant = "title" | "heading" | "body" | "small" | "caption";

export function AppText({ children, style, variant = "body", ...props }: PropsWithChildren<TextProps & { variant?: Variant }>) {
  return (
    <Text
      allowFontScaling
      style={[
        {
          color: colors.foreground,
          fontSize: typography[variant],
          lineHeight: typography[variant] * 1.45,
          fontWeight: variant === "title" || variant === "heading" ? "700" : "400"
        },
        style
      ]}
      {...props}
    >
      {children}
    </Text>
  );
}

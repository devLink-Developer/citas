import type { PropsWithChildren } from "react";
import { ActivityIndicator, Pressable, StyleSheet, ViewStyle } from "react-native";

import { colors, radius, spacing, touch } from "../theme/tokens";
import { AppText } from "./AppText";

type Props = PropsWithChildren<{
  onPress: () => void;
  disabled?: boolean;
  loading?: boolean;
  variant?: "primary" | "secondary" | "ghost" | "danger";
  accessibilityLabel: string;
  style?: ViewStyle;
}>;

export function Button({ children, onPress, disabled, loading, variant = "primary", accessibilityLabel, style }: Props) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={accessibilityLabel}
      disabled={disabled || loading}
      hitSlop={touch.hitSlop}
      onPress={onPress}
      style={({ pressed }) => [
        styles.base,
        styles[variant],
        pressed && !disabled ? styles.pressed : null,
        disabled ? styles.disabled : null,
        style
      ]}
    >
      {loading ? <ActivityIndicator color={variant === "primary" ? colors.onPrimary : colors.primary} /> : null}
      <AppText style={[styles.label, variant === "primary" || variant === "danger" ? styles.lightLabel : styles.darkLabel]}>{children}</AppText>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  base: {
    minHeight: touch.min,
    borderRadius: radius.md,
    alignItems: "center",
    justifyContent: "center",
    flexDirection: "row",
    gap: spacing.xs,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.sm
  },
  primary: { backgroundColor: colors.primary },
  secondary: { backgroundColor: colors.muted },
  ghost: { backgroundColor: "transparent" },
  danger: { backgroundColor: colors.destructive },
  pressed: { opacity: 0.82 },
  disabled: { opacity: 0.48 },
  label: { fontWeight: "700", textAlign: "center" },
  lightLabel: { color: colors.onPrimary },
  darkLabel: { color: colors.foreground }
});

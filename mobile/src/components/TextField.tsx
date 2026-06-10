import { StyleSheet, TextInput, View, type TextInputProps } from "react-native";

import { colors, radius, spacing, touch, type as typography } from "../theme/tokens";
import { AppText } from "./AppText";

type Props = TextInputProps & {
  label: string;
  error?: string;
};

export function TextField({ label, error, style, ...props }: Props) {
  return (
    <View style={styles.group}>
      <AppText variant="small" style={styles.label}>
        {label}
      </AppText>
      <TextInput
        allowFontScaling
        placeholderTextColor={colors.subtle}
        style={[styles.input, error ? styles.inputError : null, style]}
        {...props}
      />
      {error ? (
        <AppText variant="caption" accessibilityRole="alert" style={styles.error}>
          {error}
        </AppText>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  group: { gap: spacing.xs },
  label: { color: colors.subdued, fontWeight: "700" },
  input: {
    minHeight: touch.min,
    borderRadius: radius.md,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.surface,
    color: colors.foreground,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.sm,
    fontSize: typography.body
  },
  inputError: { borderColor: colors.destructive },
  error: { color: colors.destructive }
});

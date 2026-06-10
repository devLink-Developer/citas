import { AlertTriangle, CheckCircle2, WifiOff } from "lucide-react-native";
import { StyleSheet, View } from "react-native";

import { colors, radius, spacing } from "../theme/tokens";
import { AppText } from "./AppText";

type Props = {
  tone?: "info" | "error" | "success" | "offline";
  message: string;
};

export function StatusBanner({ tone = "info", message }: Props) {
  const Icon = tone === "error" ? AlertTriangle : tone === "success" ? CheckCircle2 : tone === "offline" ? WifiOff : CheckCircle2;
  const iconColor = tone === "error" ? colors.destructive : tone === "success" ? colors.success : colors.primary;
  return (
    <View style={styles.root} accessibilityRole="summary">
      <Icon size={20} color={iconColor} />
      <AppText variant="small" style={styles.text}>
        {message}
      </AppText>
    </View>
  );
}

const styles = StyleSheet.create({
  root: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
    backgroundColor: colors.muted,
    borderRadius: radius.md,
    padding: spacing.md
  },
  text: { flex: 1, color: colors.subdued }
});

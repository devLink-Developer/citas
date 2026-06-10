import { StyleSheet, View } from "react-native";

import { colors, radius, spacing } from "../theme/tokens";
import { AppText } from "./AppText";

export function ChatBubble({ text, mine, status }: { text: string; mine?: boolean; status?: string }) {
  return (
    <View style={[styles.row, mine ? styles.rowMine : styles.rowOther]}>
      <View style={[styles.bubble, mine ? styles.mine : styles.other]}>
        <AppText style={mine ? styles.mineText : styles.otherText}>{text}</AppText>
        {status ? (
          <AppText variant="caption" style={mine ? styles.mineMeta : styles.otherMeta}>
            {status}
          </AppText>
        ) : null}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", marginVertical: spacing.xs },
  rowMine: { justifyContent: "flex-end" },
  rowOther: { justifyContent: "flex-start" },
  bubble: {
    maxWidth: "84%",
    borderRadius: radius.lg,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.sm
  },
  mine: { backgroundColor: colors.bubbleMine, borderBottomRightRadius: radius.sm },
  other: { backgroundColor: colors.bubbleOther, borderBottomLeftRadius: radius.sm },
  mineText: { color: colors.onPrimary },
  otherText: { color: colors.foreground },
  mineMeta: { color: "#DBEAFE", marginTop: spacing.xxs },
  otherMeta: { color: colors.subtle, marginTop: spacing.xxs }
});

import { fireEvent, render } from "@testing-library/react-native";

import { Button } from "../Button";

describe("Button", () => {
  it("renders an accessible press target", () => {
    const onPress = jest.fn();
    const screen = render(
      <Button accessibilityLabel="Guardar cambios" onPress={onPress}>
        Guardar
      </Button>
    );

    fireEvent.press(screen.getByLabelText("Guardar cambios"));

    expect(onPress).toHaveBeenCalledTimes(1);
  });
});

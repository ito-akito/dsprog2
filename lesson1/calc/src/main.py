import math
from dataclasses import field

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=20)

        self.mode_button = ft.Button(
            content="科学演算モード",
            on_click=self.toggle_mode,
        )

    
        self.science_panel = ft.Column(visible=False)

        for labels in [
            ("sin", "cos", "tan", "x²"),
            ("√x", "10ˣ", "log", "ln"),
        ]:
            row = ft.Row(
                controls=[
                    ExtraActionButton(content=label, on_click=self.science_clicked)
                    for label in labels
                ]
            )
            self.science_panel.controls.append(row)

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),

                self.mode_button,     
                self.science_panel,   

                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def toggle_mode(self, e):
        self.science_panel.visible = not self.science_panel.visible

        if self.science_panel.visible:
            self.mode_button.content = "通常モードに戻る"
        else:
            self.mode_button.content = "科学演算モード"

        self.update()

    def science_clicked(self, e):
        operation = e.control.content

        try:
            x = float(self.result.value)

            if operation == "sin":
                result = math.sin(math.radians(x))
                if x % 180 == 0:
                    result = 0
            elif operation == "cos":
                result = math.cos(math.radians(x))
                if x % 180 == 90:
                    result = 0
            elif operation == "tan":
                if x % 180 == 90:
                    raise ValueError("この角度のtanは計算できません")
                result = math.tan(math.radians(x))
                if x % 180 == 0:
                    result = 0
            elif operation == "x²":
                result = x ** 2
            elif operation == "√x":
                result = math.sqrt(x)
            elif operation == "10ˣ":
                result = 10 ** x
            elif operation == "log":
                result = math.log10(x)
            elif operation == "ln":
                result = math.log(x)
            else:
                return

            # 表示を最大12桁の有効数字に整える
            self.result.value = f"{result:.12g}"
            self.new_operand = True

        except (ValueError, OverflowError):
            # 負の数の平方根、0以下の対数、大きすぎる計算など
            self.result.value = "Error"
            self.reset()

        self.update()

    
    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")
        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

        elif data in ("+", "-", "*", "/"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = "0"
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data in ("="):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data in ("%"):
            self.result.value = float(self.result.value) / 100
            self.reset()

        elif data in ("+/-"):
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)

            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )

        self.update()

    def format_number(self, num):
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)

        elif operator == "-":
            return self.format_number(operand1 - operand2)

        elif operator == "*":
            return self.format_number(operand1 * operand2)

        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    # create application instance
    calc = CalculatorApp()

    # add application's root control to the page
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)
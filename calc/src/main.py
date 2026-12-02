
from dataclasses import field
import math
import random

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
    color: ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors.GREY_900
    color: ft.Colors.WHITE


@ft.control
class CalculatorApp(ft.Container):

    def init(self):
        self.width = 1050
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(15)
        self.padding = 20

        self.expression = ""
        self.memory = 0
        self.degrees = True
        self.second = False
        self.just_calculated = False

        self.result = ft.Text(
            value="0",
            color=ft.Colors.WHITE,
            size=36,
        )

        self.status = ft.Text(
            value="DEG",
            color=ft.Colors.GREY_400,
            size=11,
        )

        def digit(value):
            return DigitButton(
                content=ft.Text(value, size=11, no_wrap=True),
                on_click=self.button_clicked,
            )

        def extra(value):
            return ExtraActionButton(
                content=ft.Text(value, size=11, no_wrap=True),
                on_click=self.button_clicked,
            )

        def action(value):
            return ActionButton(
                content=ft.Text(value, size=11, no_wrap=True),
                on_click=self.button_clicked,
            )

        self.content = ft.Column(
            spacing=7,
            controls=[
                ft.Row(
                    controls=[self.status],
                    alignment=ft.MainAxisAlignment.START,
                ),

                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),

                # 1段目
                ft.Row(
                    controls=[
                        extra("("), extra(")"),
                        extra("mc"), extra("m+"),
                        extra("m-"), extra("mr"),
                        extra("AC"), extra("+/-"),
                        extra("%"), action("÷"),
                    ]
                ),

                # 2段目
                ft.Row(
                    controls=[
                        extra("2nd"), extra("x²"),
                        extra("x³"), extra("xʸ"),
                        extra("eˣ"), extra("10ˣ"),
                        digit("7"), digit("8"),
                        digit("9"), action("×"),
                    ]
                ),

                # 3段目
                ft.Row(
                    controls=[
                        extra("1/x"), extra("√x"),
                        extra("∛x"), extra("∜x"),
                        extra("ln"), extra("log"),
                        digit("4"), digit("5"),
                        digit("6"), action("−"),
                    ]
                ),

                # 4段目
                ft.Row(
                    controls=[
                        extra("x!"), extra("sin"),
                        extra("cos"), extra("tan"),
                        extra("e"), extra("EE"),
                        digit("1"), digit("2"),
                        digit("3"), action("+"),
                    ]
                ),

                # 5段目
                ft.Row(
                    controls=[
                        extra("⌫"), extra("sinh"),
                        extra("cosh"), extra("tanh"),
                        extra("π"), extra("Deg"),
                        extra("Rand"), digit("0"),
                        digit("."), action("="),
                    ]
                ),
            ],
        )

    def format_number(self, number):
        if isinstance(number, complex) or not math.isfinite(number):
            raise ValueError("計算できません")

        if abs(number) < 1e-12:
            number = 0

        if float(number).is_integer():
            return str(int(number))

        return f"{number:.10g}"

    def get_functions(self):
        if self.degrees:
            sin = lambda x: math.sin(math.radians(x))
            cos = lambda x: math.cos(math.radians(x))
            tan = lambda x: math.tan(math.radians(x))
        else:
            sin = math.sin
            cos = math.cos
            tan = math.tan

        if self.second:
            sin = lambda x: math.degrees(math.asin(x))
            cos = lambda x: math.degrees(math.acos(x))
            tan = lambda x: math.degrees(math.atan(x))

        return {
            "sin": sin,
            "cos": cos,
            "tan": tan,
            "sinh": math.sinh,
            "cosh": math.cosh,
            "tanh": math.tanh,
            "ln": math.log,
            "log": math.log10,
            "sqrt": math.sqrt,
            "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
            "fourth": lambda x: math.sqrt(math.sqrt(x)),
            "exp": math.exp,
            "factorial": lambda x: math.factorial(int(x))
            if x >= 0 and float(x).is_integer()
            else (_ for _ in ()).throw(ValueError("階乗エラー")),
        }

    def calculate_expression(self):
        functions = self.get_functions()

        allowed = {
            "__builtins__": {},
            **functions,
            "pi": math.pi,
            "e": math.e,
        }

        result = eval(self.expression, allowed)

        return self.format_number(result)

    def button_clicked(self, e):
        data = e.control.content.value

        try:
            # AC
            if data == "AC":
                self.expression = ""
                self.result.value = "0"
                self.just_calculated = False
                self.second = False

            # 数字
            elif data in "0123456789" and len(data) == 1:
                if self.just_calculated:
                    self.expression = ""
                    self.just_calculated = False

                if self.expression.endswith(")"):
                    self.expression += "*"

                self.expression += data

            # 小数点
            elif data == ".":
                if self.just_calculated:
                    self.expression = ""
                    self.just_calculated = False

                self.expression += "."

            # 括弧
            elif data == "(":
                if self.just_calculated:
                    self.expression = ""
                    self.just_calculated = False

                if self.expression and (
                    self.expression[-1].isdigit()
                    or self.expression.endswith(")")
                ):
                    self.expression += "*"

                self.expression += "("

            elif data == ")":
                self.expression += ")"

            # 四則演算・累乗
            elif data in ("+", "−", "×", "÷", "xʸ"):
                operator = {
                    "−": "-",
                    "×": "*",
                    "÷": "/",
                    "xʸ": "**",
                }.get(data, data)

                self.expression += operator
                self.just_calculated = False

            # sin・cos・tan（入力済みの数字を直接計算）
            elif data in ("sin", "cos", "tan"):
                x = float(self.result.value)

                if self.second:
                    functions = {
                        "sin": math.asin,
                        "cos": math.acos,
                        "tan": math.atan,
                    }

                    value = functions[data](x)

                    if self.degrees:
                        value = math.degrees(value)

                else:
                    if self.degrees:
                        x = math.radians(x)

                    if data == "sin":
                        value = math.sin(x)

                    elif data == "cos":
                        value = math.cos(x)

                    else:
                        if abs(math.cos(x)) < 1e-10:
                            raise ValueError("計算できません")

                        value = math.tan(x)

                self.result.value = self.format_number(value)
                self.expression = self.result.value
                self.just_calculated = True

            # その他の科学計算
            elif data in (
                "sinh", "cosh", "tanh",
                "ln", "log", "√x", "∛x",
                "∜x", "eˣ", "10ˣ",
            ):
                if self.just_calculated:
                    self.expression = self.result.value
                    self.just_calculated = False

                name = {
                    "√x": "sqrt",
                    "∛x": "cbrt",
                    "∜x": "fourth",
                    "eˣ": "exp",
                    "10ˣ": "10**",
                }.get(data, data)

                self.expression += name + "("

            # 2乗・3乗
            elif data == "x²":
                self.expression += "**2"

            elif data == "x³":
                self.expression += "**3"

            # 逆数
            elif data == "1/x":
                self.expression = "1/(" + self.expression + ")"

            # 階乗
            elif data == "x!":
                self.expression = "factorial(" + self.expression + ")"

            # 定数
            elif data == "π":
                self.expression += "pi"

            elif data == "e":
                self.expression += "e"

            # 指数表記
            elif data == "EE":
                self.expression += "*10**"

            # 2nd
            elif data == "2nd":
                self.second = not self.second

            # DEG / RAD
            elif data == "Deg":
                self.degrees = not self.degrees

            # ランダム
            elif data == "Rand":
                self.expression += str(random.random())

            # メモリー
            elif data == "mc":
                self.memory = 0

            elif data == "m+":
                self.memory += float(self.calculate_expression())

            elif data == "m-":
                self.memory -= float(self.calculate_expression())

            elif data == "mr":
                self.expression += str(self.memory)

            # 符号変更
            elif data == "+/-":
                if self.expression:
                    self.expression = "-(" + self.expression + ")"
                else:
                    self.result.value = self.format_number(
                        -float(self.result.value)
                    )
                    self.expression = self.result.value

            # パーセント
            elif data == "%":
                self.expression = "(" + self.expression + ")/100"

            # 1文字削除
            elif data == "⌫":
                self.expression = self.expression[:-1]

            # 計算
            elif data == "=":
                if self.expression:
                    self.result.value = self.calculate_expression()
                    self.expression = self.result.value
                    self.just_calculated = True

            # 表示更新
            if data != "=" and data not in ("sin", "cos", "tan"):
                self.result.value = self.expression or "0"

            self.status.value = (
                ("2nd " if self.second else "")
                + ("DEG" if self.degrees else "RAD")
            )

        except Exception:
            self.result.value = "Error"
            self.expression = ""
            self.just_calculated = False

        self.update()


def main(page: ft.Page):
    page.title = "Scientific Calculator"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = ft.Colors.BLACK

    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    page.window.width = 1150
    page.window.height = 720

    calc = CalculatorApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)

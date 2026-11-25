import flet as ft


def main(page: ft.Page):

    hello_would = ft.Text("Hello Would", size=50)
#カウンター表示用のオブジェクト
    counter = ft.Text("0", size=50, data=0)
    #＋ボタンが押された時に呼び出される関数
    def increment_click(e: ft.Event[ft.FloatingActionButton]):
        counter.data += 1
        counter.value = str(counter.data)

    def decrement_click(e: ft.Event[ft.FloatingActionButton]):
            counter.data -= 1
            counter.value = str(counter.data)
    # +ボタンを描画エリアに追加
    page.floating_action_button = ft.FloatingActionButton(icon=ft.Icons.ADD, key="increment", on_click=increment_click)
    
    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Container(
                content=ft.Column(controls=[hello_would,counter],alignment=ft.MainAxisAlignment.CENTER),
                alignment=ft.Alignment.CENTER,
            ),
        ),
        ft.FloatingActionButton(icon=ft.Icons.REMOVE, key="decrement", on_click=decrement_click),
    
    )


if __name__ == "__main__":
    ft.run(main)

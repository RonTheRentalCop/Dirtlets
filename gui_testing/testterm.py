# Gemini Generated Code to Test the Terminal GUI Lib

from textual.app import App, ComposeResult
from textual.containers import Container
from textual.widgets import Button, Label

class StyledApp(App):
    CSS = """
    Screen {
        background: #1a1b26;
        align: center middle;
    }

    #card {
        width: 50;
        height: auto;
        background: #24283b;
        border: heavy #7aa2f7;
        padding: 1 2;
    }

    Label {
        color: #c0caf5;
        text-style: bold;
        margin-bottom: 1;
    }

    Button {
        width: 100%;
        background: #7aa2f7;
        color: #1a1b26;
        text-style: bold;
    }

    Button:hover {
        background: #bb9af7;
    }
    """

    def compose(self) -> ComposeResult:
        with Container(id="card"):
            yield Label("Custom Styled Terminal Card")
            yield Button("Confirm Action")

if __name__ == "__main__":
    StyledApp().run()

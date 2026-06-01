"""User interface screens (one module per screen)."""

__all__ = ["MainWindow", "WelcomeWindow"]


def __getattr__(name: str):
    if name == "MainWindow":
        from debot.ui.main_window import MainWindow

        return MainWindow
    if name == "WelcomeWindow":
        from debot.ui.welcome_window import WelcomeWindow

        return WelcomeWindow
    raise AttributeError(name)

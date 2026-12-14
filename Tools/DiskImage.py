"""Finder layout in points. Render the background with Tools/Installer.oil."""
import os

app = os.path.abspath("dist/Pomodora.app")
files = [app]
symlinks = {"Applications": "/Applications"}
icon = os.path.join(app, "Contents/Resources/Pomodora.icns")
background = os.path.abspath(".build/installer/backdrop.png")
format = "ULFO"
filesystem = "HFS+"
window_rect = ((310, 245), (660, 494))
show_status_bar = False
show_tab_view = False
show_toolbar = False
show_pathbar = False
show_sidebar = False
arrange_by = None
default_view = "icon-view"
text_size = 14
icon_size = 112
icon_locations = {"Pomodora.app": (178, 187), "Applications": (482, 187)}

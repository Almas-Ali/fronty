from fronty import ui

title = 'About'


def page():
    return ui.stack(ui.h1('About'), ui.p('Built with Fronty.'))

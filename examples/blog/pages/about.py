from fronty import action, ui

title = 'About'


@action
def subscribe(email):
    return ui.alert(f'Subscribed {email}. See you soon!', kind='success')


def page():
    return ui.stack(
        ui.h1('About'),
        ui.p('A demo of file-based routing, dynamic pages, static export and server actions.'),
        ui.card(
            ui.form(ui.field('Email', 'email', type='email', required=True), ui.button('Subscribe'), action=subscribe),
            title='Newsletter',
        ),
    )

"""HTML model, escaping, components and action wiring."""

import pytest

from fronty import action, ui


def test_any_tag_with_attributes():
    html = str(ui.a('Go', href='/x', class_='btn', data_id=3, hidden=True, disabled=False, title=None))
    assert html == '<a href="/x" class="btn" data-id="3" hidden>Go</a>'


def test_void_tags_nested_children_and_falsy_values():
    assert str(ui.input(type='text')) == '<input type="text">'
    assert str(ui.ul([ui.li(i) for i in range(2)], None, False)) == '<ul><li>0</li><li>1</li></ul>'
    assert str(ui.p((x for x in 'ab'), 1.5)) == '<p>ab1.5</p>'


def test_text_and_attributes_are_escaped():
    html = str(ui.p('<script>x</script>', title='"><img onerror=1>'))
    assert html == '<p title="&quot;&gt;&lt;img onerror=1&gt;">&lt;script&gt;x&lt;/script&gt;</p>'


def test_raw_and_foreign_html_objects_are_trusted():
    class Markup(str):
        def __html__(self):
            return str(self)

    assert str(ui.div(ui.raw('<b>ok</b>'), Markup('<i>x</i>'))) == '<div><b>ok</b><i>x</i></div>'


def test_custom_element_names():
    assert str(ui.my_widget()) == '<my-widget></my-widget>'


def test_invalid_tag_and_attribute_names_are_rejected():
    with pytest.raises(ValueError, match='tag'):
        ui.el('script><img')
    with pytest.raises(ValueError, match='attribute'):
        str(ui.div(**{'x onload': '1'}))


@action
def ping():
    return 'pong'


def test_action_wiring():
    assert str(ui.button('Hi', on_click=ping, swap='#out')) == (
        '<button data-fx="test_ui.ping" data-fx-swap="#out">Hi</button>'
    )
    assert 'data-fx="test_ui.ping"' in str(ui.form(action=ping))


def test_undecorated_and_lambda_actions_are_rejected():
    with pytest.raises(TypeError, match=r'@fronty\.action'):
        ui.button('x', on_click=print)
    with pytest.raises(TypeError, match='module-level'):
        action(lambda: None)


def test_components():
    assert 'aria-current="page"' in str(ui.navbar('S', {'Home': '/', 'B': '/b'}, current='/'))
    assert str(ui.grid(ui.card('a', title='T'))) == (
        '<div class="fx-grid" style="--fx-min:240px;"><article class="fx-card"><h3>T</h3>a</article></div>'
    )
    assert 'style="--fx-gap:1rem;color:red"' in str(ui.stack(style='color:red'))
    assert '<td>1</td>' in str(ui.data_table([{'a': 1}]))
    assert str(ui.data_table([])).count('<tr>') == 1
    assert 'role="alert"' in str(ui.alert('no', kind='error'))
    assert '<textarea name="m" id="m">hi</textarea>' in str(ui.field('M', 'm', type='textarea', value='hi'))
    assert 'class="btn ghost"' in str(ui.link_button('x', '/', 'ghost'))
    assert str(ui.hero('T')) == '<section class="fx-hero"><h1>T</h1></section>'
    assert 'fx-badge' in str(ui.badge('new'))
    assert 'row' in dir(ui)

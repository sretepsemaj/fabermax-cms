from html import escape

import pytest

from app.services.site_import.apply.plain_text import (
    drawable,
    plain_html,
    rewrite_inline,
)
from app.services.site_import.apply.text_chunks import split_plain_text
from app.services.site_import.apply.visibility import page_missing_parts


def test_html_to_plain_paragraphs_and_sentence_links():
    rejected = []
    result = plain_html('<h2>Heading</h2><p>Before <b>bold</b> &amp; '
                        '<a href="/old">[the] story</a>, after<br>next line.</p>'
                        '<p><a href="javascript:alert(1)">Keep\n\nme</a></p>',
                        'https://old.example/about', rejected.append)
    assert result == 'Heading\n\nBefore bold & [the story](https://old.example/old), after next line.\n\nKeep me'
    assert rejected == ['javascript:alert(1)']
    result = rewrite_inline(result, 'https://old.example/about', {'/old': '/work/new'}, lambda *a: pytest.fail(str(a)))
    assert '[the story](/work/new), after' in result


@pytest.mark.parametrize('address', ['/../no', '//evil.example', '/query?a=1', 'relative', 'mailto:', 'tel:no',
                                     'https://a:b@outside.example', 'https:///outside.example', 'https://outside.example/a b'])
def test_undrawable_addresses(address):
    assert not drawable(address)


def test_paragraph_first_splits_keep_link_atoms_and_report_unsplittable():
    token = '[a label with several words](/work/new)'
    paragraphs = ['first ' * 20 + token, 'second ' * 20 + token]
    assert split_plain_text('\n\n'.join(paragraphs), 200) == paragraphs
    text = 'start ' * 40 + token + ' end' * 40
    chunks = split_plain_text(text, 100)
    assert all(len(chunk) <= 100 for chunk in chunks)
    assert sum(token in chunk for chunk in chunks) == 1
    assert ' '.join(chunks).split() == text.split()
    punctuation = 'start ' * 40 + '(' + token + '), after.'
    chunks = split_plain_text(punctuation, 100)
    assert ' '.join(chunks).split() == punctuation.split()
    assert any('(' + token + '),' in chunk for chunk in chunks)
    with pytest.raises(ValueError, match='Unsplittable text token'):
        split_plain_text('[a very long label](/work/new)', 10)


def content(value):
    return {'sections': [{'id': 'words', 'content': {'unknown_prose': value}}]}


@pytest.mark.parametrize('value', ['<p>Words</p>', '<a href="/about">Words</a>', '<h2>Words</h2>',
                                  '<br>Words', 'href="/about" Words', '&lt;p&gt;Words',
                                  'Read [the words](/about).'])
def test_visible_code_and_unconverted_links_fail_with_identity(value):
    issues = page_missing_parts('/about', content(value), '<main>' + escape(value) + '</main>')
    assert any(i['message'].startswith('Code shown as words: ') for i in issues)
    assert all(i['details']['sectionId'] == 'words' and i['details']['sectionPosition'] == 1
               and i['details']['part'].endswith('unknown_prose') for i in issues)


def test_link_labels_are_prose_not_urls_and_real_markup_is_not_code():
    html = '<head><style>p{color:red}</style></head><body>Read <a href="/about">the words</a>.'
    html += '<script>"<p>"</script></body>'
    assert page_missing_parts('/about', content('Read [the words](/about).'), html) == []
    for literal in ['[bad](javascript:alert(1))', '[partial](/about', '[bad](relative)']:
        assert page_missing_parts('/about', content(literal), '<p>' + escape(literal) + '</p>') == []


def test_split_links_to_one_address_become_one_link_with_sentence_spaces():
    # IMP-PAG-6: Mary's Portfolios splits one link into "Click " + "here ...".
    html = ('<h3><a href="http://ventanafineart.com/mary-silverwood" target="_blank">Click </a>'
            '<a href="http://ventanafineart.com/mary-silverwood">here to view the collection&nbsp;</a></h3>')
    assert plain_html(html, "https://old.example/portfolios") == (
        "[Click here to view the collection](http://ventanafineart.com/mary-silverwood)")
    # Different addresses stay separate links, with the sentence's own spacing kept.
    html = '<p>See <a href="/a">one</a> and <a href="/b">two</a>.</p>'
    assert plain_html(html, "https://old.example/") == (
        "See [one](https://old.example/a) and [two](https://old.example/b).")


def test_links_to_the_builders_own_address_move_to_the_new_page():
    # IMP-PAG-6: Mary's "( full bio )" used marysilverwood.squarespace.com, not marysilverwood.com.
    value = "Read the [( full bio )](https://marysilverwood.squarespace.com/mary-silverwood-about-continued)."
    targets = {"/mary-silverwood-about-continued": "/mary-silverwood-about-continued"}
    rejected = []
    moved = rewrite_inline(value, "https://marysilverwood.com/about", targets,
                           lambda address, part: rejected.append(address),
                           hosts=["marysilverwood.squarespace.com"])
    assert moved == "Read the [( full bio )](/mary-silverwood-about-continued)."
    # Without the site's own builder address, another host stays an outside link.
    kept = rewrite_inline(value, "https://marysilverwood.com/about", targets, lambda address, part: None)
    assert kept == value and rejected == []

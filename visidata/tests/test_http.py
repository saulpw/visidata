from visidata.loaders.http import parse_header_links


def test_parse_header_links_quoted_equals_in_parameter():
    link_header = '<https://example.com/1>; rel="next"; title="a=b"'
    assert parse_header_links(link_header) == [
        {'url': 'https://example.com/1', 'rel': 'next', 'title': 'a=b'},
    ]


def test_parse_header_links_rel_next():
    link_header = '<https://example.com/2>; rel="next"'
    assert parse_header_links(link_header) == [
        {'url': 'https://example.com/2', 'rel': 'next'},
    ]

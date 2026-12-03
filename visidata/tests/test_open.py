from visidata import Path, vd


class TestOpenPath:
    def test_filetype_overrides_url_scheme(self):
        'explicit -f filetype whose open_<filetype> reads urls wins over url-scheme dispatch  #3126'
        def open_myfiletype(p):
            return ('open_myfiletype', str(p))
        open_myfiletype.opensUrls = True
        vd.open_myfiletype = open_myfiletype
        vd.openurl_myscheme = lambda p, **kwargs: ('openurl_myscheme', str(p))

        p = Path('myscheme://host/db')

        # with explicit filetype, the open_<filetype> loader is used
        assert vd.openPath(p, filetype='myfiletype')[0] == 'open_myfiletype'

        # without a filetype, dispatch falls back to the url scheme
        assert vd.openPath(p)[0] == 'openurl_myscheme'

    def test_file_filetype_keeps_url_scheme(self):
        'explicit -f for a file-only loader still fetches through the url scheme  #3278'
        vd.openurl_myscheme = lambda p, filetype=None: ('openurl_myscheme', filetype)

        p = Path('myscheme://host/data?format=csv')

        assert vd.openPath(p, filetype='csv') == ('openurl_myscheme', 'csv')

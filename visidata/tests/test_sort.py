from visidata import vd, Path


class TestOrderBy:
    def test_orderby_without_active_command(self, tmp_path):
        'orderBy called from a loader during startup (no active command) must not crash (e.g. vgit status sheet sort-by-modtime)'
        p = Path(tmp_path / 'test.csv')
        p.write_text('n\n2\n1\n3\n')
        vs = vd.openPath(p)
        vs.reload()
        vd.sync()  # wait for the asyncthread reload
        assert vd.activeCommand is None

        vs.orderBy(vs.columns[0], reverse=True)
        vd.sync()  # wait for the asyncthread sort
        assert [r[0] for r in vs.rows] == ['3', '2', '1']
